import Foundation
import UIKit
import os

/// Reads catalog JSON from disk. Files are found by suffix anywhere under a directory, so
/// it does not matter whether the build keeps or flattens the `Resources/Catalog` folders.
nonisolated enum CatalogLoader {
    private static let logger = Logger(subsystem: "StuffieStudio", category: "Catalog")

    /// Decodes every catalog file under `directory`. Files that fail to decode are reported
    /// and skipped.
    static func loadRaw(directory: URL) -> (raw: RawCatalog, issues: [CatalogIssue]) {
        var raw = RawCatalog()
        var issues: [CatalogIssue] = []
        let decoder = JSONDecoder()

        func decode<Value: Decodable>(_ type: Value.Type, from url: URL) -> Value? {
            do {
                return try decoder.decode(type, from: Data(contentsOf: url))
            } catch {
                issues.append(CatalogIssue(source: url.lastPathComponent, message: describe(error)))
                return nil
            }
        }

        // Sorted so loading is deterministic, which keeps "first duplicate wins" stable.
        for url in jsonFiles(under: directory).sorted(by: { $0.lastPathComponent < $1.lastPathComponent }) {
            let name = url.lastPathComponent
            if name.hasSuffix(".animal.json") {
                if let animal = decode(Animal.self, from: url) { raw.animals.append(animal) }
            } else if name.hasSuffix(".item.json") {
                if let item = decode(WardrobeItem.self, from: url) { raw.items.append(item) }
            } else if name.hasSuffix(".outfit.json") {
                if let outfit = decode(Outfit.self, from: url) { raw.outfits.append(outfit) }
            } else if name.hasSuffix(".place.json") {
                if let place = decode(Place.self, from: url) { raw.places.append(place) }
            } else if name == "charms.json" {
                raw.charms += decode([Charm].self, from: url) ?? []
            } else if name == "names.json" {
                raw.names += decode([String].self, from: url) ?? []
            }
        }
        return (raw, issues)
    }

    /// Loads and validates the catalog under `directory`.
    static func load(
        directory: URL,
        assetExists: (String) -> Bool
    ) -> (catalog: Catalog, issues: [CatalogIssue]) {
        let (raw, loadIssues) = loadRaw(directory: directory)
        let (catalog, validationIssues) = CatalogValidator.validate(raw, assetExists: assetExists)
        return (catalog, loadIssues + validationIssues)
    }

    /// Loads the catalog shipped in the app bundle, checking assets against its asset catalog.
    static func load(bundle: Bundle) -> (catalog: Catalog, issues: [CatalogIssue]) {
        guard let directory = bundle.resourceURL else {
            return (.empty, [CatalogIssue(source: "bundle", message: "has no resource directory")])
        }
        return load(directory: directory) { name in
            UIImage(named: name, in: bundle, with: nil) != nil
        }
    }

    /// The app's catalog. Problems are logged; in DEBUG builds they also stop the app so
    /// broken content is noticed immediately.
    static func loadBundled() -> Catalog {
        let (catalog, issues) = load(bundle: .main)
        for issue in issues {
            logger.error("Catalog problem — \(issue.description, privacy: .public)")
        }
        assert(issues.isEmpty, "Catalog problems:\n" + issues.map(\.description).joined(separator: "\n"))
        return catalog
    }

    private static func jsonFiles(under directory: URL) -> [URL] {
        guard let enumerator = FileManager.default.enumerator(
            at: directory,
            includingPropertiesForKeys: nil,
            options: [.skipsHiddenFiles]
        ) else { return [] }
        var files: [URL] = []
        for case let url as URL in enumerator where url.pathExtension == "json" {
            files.append(url)
        }
        return files
    }

    private static func describe(_ error: any Error) -> String {
        switch error {
        case DecodingError.keyNotFound(let key, _):
            "missing field `\(key.stringValue)`"
        case DecodingError.typeMismatch(_, let context), DecodingError.valueNotFound(_, let context):
            "wrong type at `\(path(context))`: \(context.debugDescription)"
        case DecodingError.dataCorrupted(let context):
            "invalid value at `\(path(context))`: \(context.debugDescription)"
        default:
            error.localizedDescription
        }
    }

    private static func path(_ context: DecodingError.Context) -> String {
        context.codingPath.map(\.stringValue).joined(separator: ".")
    }
}
