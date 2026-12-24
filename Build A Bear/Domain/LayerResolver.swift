import Foundation

/// One image to draw, already assigned to its z-order band.
nonisolated struct ResolvedLayer: Identifiable, Equatable, Sendable {
    /// Stable per image so SwiftUI can animate layers appearing and disappearing.
    let id: String
    let asset: String
    let band: Band
}

/// Turns a design into the ordered list of images that draw it. See docs/SPEC.md §4.4.
nonisolated enum LayerResolver {

    /// Layers for a whole friend, sorted back to front. Unknown animal or item IDs are
    /// skipped, never fatal, because saved designs may refer to content that was removed.
    static func layers(for design: PlushieDesign, catalog: Catalog) -> [ResolvedLayer] {
        var layers: [ResolvedLayer] = []

        if let animal = catalog.animal(design.animalID) {
            layers += self.layers(for: animal)
        }
        // Iterate slots in a fixed order so the result never depends on dictionary order.
        for slot in Slot.allCases {
            guard let itemID = design.itemID(in: slot), let item = catalog.item(itemID) else { continue }
            layers += self.layers(for: item)
        }
        return sorted(layers)
    }

    /// The animal's own layers, sorted back to front.
    static func layers(for animal: Animal) -> [ResolvedLayer] {
        var layers: [ResolvedLayer] = []
        if let back = animal.layers.back {
            layers.append(ResolvedLayer(id: back, asset: back, band: .animalBack))
        }
        layers.append(ResolvedLayer(id: animal.layers.body, asset: animal.layers.body, band: .animalBody))
        layers.append(ResolvedLayer(id: animal.layers.head, asset: animal.layers.head, band: .animalHead))
        if let front = animal.layers.front {
            layers.append(ResolvedLayer(id: front, asset: front, band: .animalFront))
        }
        return layers
    }

    /// The layers of items on their own, with no animal — used for wardrobe tiles.
    static func layers(for items: [WardrobeItem]) -> [ResolvedLayer] {
        sorted(items.flatMap { layers(for: $0) })
    }

    private static func layers(for item: WardrobeItem) -> [ResolvedLayer] {
        item.layers.map { layer in
            ResolvedLayer(id: layer.asset, asset: layer.asset, band: item.band(for: layer))
        }
    }

    /// Sorts by band, keeping the original order within a band.
    private static func sorted(_ layers: [ResolvedLayer]) -> [ResolvedLayer] {
        layers.enumerated()
            .sorted { lhs, rhs in
                if lhs.element.band != rhs.element.band {
                    return lhs.element.band < rhs.element.band
                }
                return lhs.offset < rhs.offset
            }
            .map(\.element)
    }
}
