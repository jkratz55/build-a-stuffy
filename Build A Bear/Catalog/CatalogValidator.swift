import Foundation

/// A problem found in catalog content. Never shown to the player; logged for developers.
nonisolated struct CatalogIssue: Equatable, Sendable, CustomStringConvertible {
    /// The file name or entity (`item raincoat`) the problem is in.
    let source: String
    let message: String

    var description: String { "\(source): \(message)" }
}

/// Catalog content exactly as decoded from disk, before validation.
nonisolated struct RawCatalog: Sendable {
    var animals: [Animal] = []
    var items: [WardrobeItem] = []
    var outfits: [Outfit] = []
    var places: [Place] = []
    var charms: [Charm] = []
    var names: [String] = []
}

/// Checks catalog content (docs/SPEC.md §6.4) and builds a `Catalog` from the valid part.
/// Invalid entries are dropped and reported, so bad content can never crash a release build.
nonisolated enum CatalogValidator {

    /// - Parameter assetExists: returns true when an image with that name is in the asset catalog.
    static func validate(
        _ raw: RawCatalog,
        assetExists: (String) -> Bool
    ) -> (catalog: Catalog, issues: [CatalogIssue]) {
        var issues: [CatalogIssue] = []

        func unique<Entity: Identifiable>(_ entities: [Entity], kind: String) -> [Entity] where Entity.ID == String {
            var seen = Set<String>()
            return entities.filter { entity in
                if seen.insert(entity.id).inserted { return true }
                issues.append(CatalogIssue(source: "\(kind) \(entity.id)", message: "duplicate ID; keeping the first"))
                return false
            }
        }

        func missing(_ assets: [String]) -> [String] {
            assets.filter { !assetExists($0) }
        }

        let animals = unique(raw.animals, kind: "animal").filter { animal in
            let assets = [animal.layers.back, animal.layers.body, animal.layers.head, animal.layers.front].compactMap { $0 }
            let absent = missing(assets)
            if !absent.isEmpty {
                issues.append(CatalogIssue(source: "animal \(animal.id)", message: "missing assets: \(absent.joined(separator: ", "))"))
            }
            return absent.isEmpty
        }

        let items = unique(raw.items, kind: "item").filter { item in
            var problems: [String] = []
            if item.layers.isEmpty { problems.append("has no layers") }
            let absent = missing(item.layers.map(\.asset))
            if !absent.isEmpty { problems.append("missing assets: \(absent.joined(separator: ", "))") }
            if item.blocks.contains(item.slot) { problems.append("blocks its own slot") }
            if item.blocks.contains(where: { item.slot.exclusiveWith.contains($0) }) {
                problems.append("lists a slot in `blocks` that its own slot already excludes")
            }
            if let crop = item.thumbnailCrop, crop.count != 4 || crop[2] <= 0 || crop[3] <= 0 {
                problems.append("thumbnailCrop must be [x, y, width, height] with a positive size")
            }
            for problem in problems {
                issues.append(CatalogIssue(source: "item \(item.id)", message: problem))
            }
            return problems.isEmpty
        }
        let itemsByID = Dictionary(items.map { ($0.id, $0) }, uniquingKeysWith: { first, _ in first })

        let places = unique(raw.places, kind: "place").filter { place in
            let exists = assetExists(place.asset)
            if !exists {
                issues.append(CatalogIssue(source: "place \(place.id)", message: "missing asset: \(place.asset)"))
            }
            return exists
        }

        let charms = unique(raw.charms, kind: "charm").filter { charm in
            let exists = assetExists(charm.asset)
            if !exists {
                issues.append(CatalogIssue(source: "charm \(charm.id)", message: "missing asset: \(charm.asset)"))
            }
            return exists
        }

        let outfits = unique(raw.outfits, kind: "outfit").filter { outfit in
            var problems: [String] = []
            if outfit.items.isEmpty { problems.append("has no items") }
            let unknown = outfit.items.filter { itemsByID[$0] == nil }
            if !unknown.isEmpty { problems.append("unknown items: \(unknown.joined(separator: ", "))") }

            let pieces = outfit.items.compactMap { itemsByID[$0] }
            let slots = pieces.map(\.slot)
            if Set(slots).count != slots.count { problems.append("has two items in the same slot") }
            if slots.contains(.fullBody) && (slots.contains(.top) || slots.contains(.bottom)) {
                problems.append("mixes a fullBody item with a top or bottom")
            }
            for piece in pieces where piece.blocks.contains(where: slots.contains) {
                problems.append("\(piece.id) blocks a slot another piece uses")
            }
            for problem in problems {
                issues.append(CatalogIssue(source: "outfit \(outfit.id)", message: problem))
            }
            return problems.isEmpty
        }

        if !places.isEmpty && !places.contains(where: { $0.id == PlushieDesign.defaultPlaceID }) {
            issues.append(CatalogIssue(source: "places", message: "the default place `\(PlushieDesign.defaultPlaceID)` is missing"))
        }

        var seenNames = Set<String>()
        let names = raw.names
            .map { $0.trimmingCharacters(in: .whitespacesAndNewlines) }
            .filter { !$0.isEmpty && seenNames.insert($0).inserted }

        let catalog = Catalog(animals: animals, items: items, outfits: outfits, places: places, charms: charms, names: names)
        return (catalog, issues)
    }
}
