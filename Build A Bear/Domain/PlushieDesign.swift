import Foundation

/// Everything needed to draw a friend. This is what gets saved, so changes must stay
/// backward compatible: add optional fields and bump `schemaVersion`, never rename.
nonisolated struct PlushieDesign: Codable, Equatable, Sendable {
    static let currentSchemaVersion = 1
    static let defaultPlaceID = "workshop"

    var schemaVersion: Int
    var animalID: String
    /// `Slot.rawValue` → item ID. String keys keep the JSON a plain object and let old
    /// builds ignore slots they do not know.
    var equipped: [String: String]
    var placeID: String
    var charmID: String?
    var fluff: FluffLevel

    init(
        animalID: String,
        equipped: [String: String] = [:],
        placeID: String = PlushieDesign.defaultPlaceID,
        charmID: String? = nil,
        fluff: FluffLevel = .cuddly
    ) {
        self.schemaVersion = Self.currentSchemaVersion
        self.animalID = animalID
        self.equipped = equipped
        self.placeID = placeID
        self.charmID = charmID
        self.fluff = fluff
    }

    init(from decoder: any Decoder) throws {
        let container = try decoder.container(keyedBy: CodingKeys.self)
        schemaVersion = try container.decodeIfPresent(Int.self, forKey: .schemaVersion) ?? 1
        animalID = try container.decode(String.self, forKey: .animalID)
        equipped = try container.decodeIfPresent([String: String].self, forKey: .equipped) ?? [:]
        placeID = try container.decodeIfPresent(String.self, forKey: .placeID) ?? Self.defaultPlaceID
        charmID = try container.decodeIfPresent(String.self, forKey: .charmID)
        // An unknown fluff value from a newer build falls back rather than failing the load.
        let rawFluff = try container.decodeIfPresent(String.self, forKey: .fluff)
        fluff = rawFluff.flatMap(FluffLevel.init(rawValue:)) ?? .cuddly
    }

    /// The ID of the item worn in a slot, if any.
    func itemID(in slot: Slot) -> String? {
        equipped[slot.rawValue]
    }

    /// A copy that can always be drawn with this catalog: an animal the catalog does not
    /// have becomes its first animal, and an unknown place becomes the default place.
    /// Unknown items are left alone — they are simply not drawn — so nothing is lost if
    /// the content comes back in a later version.
    func repaired(for catalog: Catalog) -> PlushieDesign {
        var result = self
        if catalog.animal(animalID) == nil, let fallback = catalog.animals.first {
            result.animalID = fallback.id
        }
        if catalog.place(placeID) == nil,
           let fallback = catalog.place(Self.defaultPlaceID) ?? catalog.places.first {
            result.placeID = fallback.id
        }
        return result
    }

    /// True when the item with this ID is currently worn.
    func isWearing(_ item: WardrobeItem) -> Bool {
        equipped[item.slot.rawValue] == item.id
    }
}
