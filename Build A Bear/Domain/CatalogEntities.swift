import Foundation
import CoreGraphics

/// The asset names of an animal's art layers. `back` and `front` are optional.
nonisolated struct AnimalLayers: Codable, Hashable, Sendable {
    var back: String?
    var body: String
    var head: String
    var front: String?
}

/// A stuffed animal the player can pick. See docs/SPEC.md §3.1.
nonisolated struct Animal: Codable, Identifiable, Hashable, Sendable {
    let id: String
    let name: String
    let sortOrder: Int
    let layers: AnimalLayers
}

/// One image of a wearable item, and the band it is drawn in.
nonisolated struct ItemLayer: Codable, Hashable, Sendable {
    let asset: String
    /// When nil the band of the item's slot is used.
    let band: Band?

    init(asset: String, band: Band? = nil) {
        self.asset = asset
        self.band = band
    }
}

/// Something a friend can wear or hold. See docs/SPEC.md §3.2–§3.4.
nonisolated struct WardrobeItem: Codable, Identifiable, Hashable, Sendable {
    let id: String
    let name: String
    let slot: Slot
    let sortOrder: Int
    let layers: [ItemLayer]
    /// Other slots that must be empty while this item is worn.
    let blocks: [Slot]
    /// `[x, y, width, height]` in artboard units, or nil for the slot default.
    let thumbnailCrop: [Double]?

    init(
        id: String,
        name: String,
        slot: Slot,
        sortOrder: Int = 0,
        layers: [ItemLayer],
        blocks: [Slot] = [],
        thumbnailCrop: [Double]? = nil
    ) {
        self.id = id
        self.name = name
        self.slot = slot
        self.sortOrder = sortOrder
        self.layers = layers
        self.blocks = blocks
        self.thumbnailCrop = thumbnailCrop
    }

    init(from decoder: any Decoder) throws {
        let container = try decoder.container(keyedBy: CodingKeys.self)
        id = try container.decode(String.self, forKey: .id)
        name = try container.decode(String.self, forKey: .name)
        slot = try container.decode(Slot.self, forKey: .slot)
        sortOrder = try container.decode(Int.self, forKey: .sortOrder)
        layers = try container.decode([ItemLayer].self, forKey: .layers)
        blocks = try container.decodeIfPresent([Slot].self, forKey: .blocks) ?? []
        thumbnailCrop = try container.decodeIfPresent([Double].self, forKey: .thumbnailCrop)
    }

    /// The band a layer of this item is drawn in.
    func band(for layer: ItemLayer) -> Band {
        layer.band ?? slot.band
    }

    /// Region of the artboard shown on this item's wardrobe tile.
    var cropRect: CGRect {
        guard let crop = thumbnailCrop, crop.count == 4, crop[2] > 0, crop[3] > 0 else {
            return slot.defaultThumbnailCrop
        }
        return CGRect(x: crop[0], y: crop[1], width: crop[2], height: crop[3])
    }
}

/// A named set of items put on with one tap. See docs/SPEC.md §3.3.
nonisolated struct Outfit: Codable, Identifiable, Hashable, Sendable {
    let id: String
    let name: String
    let sortOrder: Int
    let items: [String]
}

/// A background scene. See docs/SPEC.md §3.5.
nonisolated struct Place: Codable, Identifiable, Hashable, Sendable {
    let id: String
    let name: String
    let sortOrder: Int
    let asset: String
}

/// A wish charm. See docs/SPEC.md §3.6.
nonisolated struct Charm: Codable, Identifiable, Hashable, Sendable {
    let id: String
    let name: String
    let asset: String
}
