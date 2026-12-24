import Foundation
import SwiftData

/// A friend the player has made (or is in the middle of making, when `isDraft` is true).
///
/// The look is stored as one JSON blob (`PlushieDesign`) rather than as columns, so the
/// design can grow new optional fields without a database migration. See docs/SPEC.md §6.6.
@Model
final class SavedFriend {
    @Attribute(.unique) var id: UUID
    var name: String
    /// JSON-encoded `PlushieDesign`. Read and write it through `design` / `setDesign`.
    var designJSON: Data
    var isFavorite: Bool
    var isDraft: Bool
    /// The "Made on" date: when the friend was put on the shelf (or started, for a draft).
    var createdAt: Date
    var updatedAt: Date
    /// A picture of the friend in its place, shown on the shelf.
    @Attribute(.externalStorage) var thumbnailPNG: Data?

    init(
        id: UUID = UUID(),
        name: String = "",
        design: PlushieDesign,
        isDraft: Bool = true,
        isFavorite: Bool = false,
        now: Date = .now
    ) {
        self.id = id
        self.name = name
        self.designJSON = Self.encode(design)
        self.isFavorite = isFavorite
        self.isDraft = isDraft
        self.createdAt = now
        self.updatedAt = now
    }

    /// The stored look, or nil if the stored data cannot be read.
    var design: PlushieDesign? {
        try? JSONDecoder().decode(PlushieDesign.self, from: designJSON)
    }

    /// The look, repaired so it can always be drawn with this catalog: a missing or
    /// unreadable animal becomes the first animal, an unknown place the default place.
    func design(in catalog: Catalog) -> PlushieDesign {
        (design ?? PlushieDesign(animalID: "")).repaired(for: catalog)
    }

    func setDesign(_ design: PlushieDesign, now: Date = .now) {
        designJSON = Self.encode(design)
        updatedAt = now
    }

    private static func encode(_ design: PlushieDesign) -> Data {
        let encoder = JSONEncoder()
        encoder.outputFormatting = .sortedKeys
        return (try? encoder.encode(design)) ?? Data()
    }
}
