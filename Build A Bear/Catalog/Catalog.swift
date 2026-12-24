import Foundation
import SwiftUI

/// All bundled content, validated and indexed. Immutable once built.
nonisolated struct Catalog: Sendable {
    let animals: [Animal]
    let items: [WardrobeItem]
    let outfits: [Outfit]
    let places: [Place]
    let charms: [Charm]
    let names: [String]

    private let animalsByID: [String: Animal]
    private let itemsByID: [String: WardrobeItem]
    private let outfitsByID: [String: Outfit]
    private let placesByID: [String: Place]
    private let charmsByID: [String: Charm]
    private let itemsBySlot: [Slot: [WardrobeItem]]

    /// Entities are sorted by `sortOrder`, then ID. IDs are assumed unique — run content
    /// through `CatalogValidator` first; if they are not, the first one wins.
    init(
        animals: [Animal] = [],
        items: [WardrobeItem] = [],
        outfits: [Outfit] = [],
        places: [Place] = [],
        charms: [Charm] = [],
        names: [String] = []
    ) {
        self.animals = animals.sorted { ($0.sortOrder, $0.id) < ($1.sortOrder, $1.id) }
        self.items = items.sorted { ($0.sortOrder, $0.id) < ($1.sortOrder, $1.id) }
        self.outfits = outfits.sorted { ($0.sortOrder, $0.id) < ($1.sortOrder, $1.id) }
        self.places = places.sorted { ($0.sortOrder, $0.id) < ($1.sortOrder, $1.id) }
        self.charms = charms
        self.names = names

        animalsByID = Dictionary(self.animals.map { ($0.id, $0) }, uniquingKeysWith: { first, _ in first })
        itemsByID = Dictionary(self.items.map { ($0.id, $0) }, uniquingKeysWith: { first, _ in first })
        outfitsByID = Dictionary(self.outfits.map { ($0.id, $0) }, uniquingKeysWith: { first, _ in first })
        placesByID = Dictionary(self.places.map { ($0.id, $0) }, uniquingKeysWith: { first, _ in first })
        charmsByID = Dictionary(self.charms.map { ($0.id, $0) }, uniquingKeysWith: { first, _ in first })
        itemsBySlot = Dictionary(grouping: self.items, by: \.slot)
    }

    static let empty = Catalog()

    func animal(_ id: String) -> Animal? { animalsByID[id] }
    func item(_ id: String) -> WardrobeItem? { itemsByID[id] }
    func outfit(_ id: String) -> Outfit? { outfitsByID[id] }
    func place(_ id: String) -> Place? { placesByID[id] }
    func charm(_ id: String) -> Charm? { charmsByID[id] }

    /// Items for a slot, in display order.
    func items(in slot: Slot) -> [WardrobeItem] {
        itemsBySlot[slot] ?? []
    }

    /// Items shown in a wardrobe tab, in display order.
    func items(in category: WardrobeCategory) -> [WardrobeItem] {
        items.filter { category.slots.contains($0.slot) }
    }

    /// The pieces of an outfit that exist in this catalog, in the outfit's own order.
    func items(of outfit: Outfit) -> [WardrobeItem] {
        outfit.items.compactMap { itemsByID[$0] }
    }
}

extension EnvironmentValues {
    /// The content catalog. Set once at the app root; previews and tests can inject their own.
    @Entry var catalog: Catalog = .empty
}
