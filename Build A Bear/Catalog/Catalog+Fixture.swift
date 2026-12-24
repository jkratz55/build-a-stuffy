#if DEBUG
import Foundation

/// A small made-up catalog for unit tests and logic-only previews. Its asset names do not
/// exist in the asset catalog, so use the bundled catalog when you need to see real art.
nonisolated extension Catalog {
    static let fixture = Catalog(
        animals: [
            Animal(id: "bear", name: "Bear", sortOrder: 10,
                   layers: AnimalLayers(back: "bear-back", body: "bear-body", head: "bear-head", front: nil)),
            Animal(id: "unicorn", name: "Unicorn", sortOrder: 20,
                   layers: AnimalLayers(back: nil, body: "unicorn-body", head: "unicorn-head", front: "unicorn-front")),
        ],
        items: [
            WardrobeItem(id: "tee", name: "Tee", slot: .top, sortOrder: 10, layers: [ItemLayer(asset: "tee")]),
            WardrobeItem(id: "coat", name: "Coat", slot: .top, sortOrder: 20, layers: [ItemLayer(asset: "coat")]),
            WardrobeItem(id: "jeans", name: "Jeans", slot: .bottom, sortOrder: 10, layers: [ItemLayer(asset: "jeans")]),
            WardrobeItem(id: "skirt", name: "Skirt", slot: .bottom, sortOrder: 20, layers: [ItemLayer(asset: "skirt")]),
            WardrobeItem(id: "dress", name: "Dress", slot: .fullBody, sortOrder: 10, layers: [ItemLayer(asset: "dress")]),
            WardrobeItem(id: "suit", name: "Space Suit", slot: .fullBody, sortOrder: 20, layers: [ItemLayer(asset: "suit")]),
            WardrobeItem(id: "shoes", name: "Shoes", slot: .feet, sortOrder: 10, layers: [ItemLayer(asset: "shoes")]),
            WardrobeItem(id: "boots", name: "Boots", slot: .feet, sortOrder: 20, layers: [ItemLayer(asset: "boots")]),
            WardrobeItem(id: "cap", name: "Cap", slot: .head, sortOrder: 10, layers: [ItemLayer(asset: "cap")]),
            // Blocks the face slot, like the space helmet in the real catalog.
            WardrobeItem(id: "helmet", name: "Helmet", slot: .head, sortOrder: 20,
                         layers: [ItemLayer(asset: "helmet")], blocks: [.face]),
            WardrobeItem(id: "glasses", name: "Glasses", slot: .face, sortOrder: 10, layers: [ItemLayer(asset: "glasses")]),
            WardrobeItem(id: "mask", name: "Mask", slot: .face, sortOrder: 20, layers: [ItemLayer(asset: "mask")]),
            WardrobeItem(id: "scarf", name: "Scarf", slot: .neck, sortOrder: 10, layers: [ItemLayer(asset: "scarf")]),
            // Two layers in different bands, like the real hero cape.
            WardrobeItem(id: "cape", name: "Cape", slot: .back, sortOrder: 10,
                         layers: [ItemLayer(asset: "cape-back"), ItemLayer(asset: "cape-clasp", band: .neck)]),
            WardrobeItem(id: "wings", name: "Wings", slot: .back, sortOrder: 20, layers: [ItemLayer(asset: "wings")]),
            WardrobeItem(id: "purse", name: "Purse", slot: .heldLeft, sortOrder: 10, layers: [ItemLayer(asset: "purse")]),
            WardrobeItem(id: "wand", name: "Wand", slot: .heldRight, sortOrder: 10, layers: [ItemLayer(asset: "wand")]),
        ],
        outfits: [
            Outfit(id: "rainy", name: "Rainy Day", sortOrder: 10, items: ["coat", "jeans", "boots", "cap", "purse"]),
            Outfit(id: "space", name: "Astronaut", sortOrder: 20, items: ["suit", "helmet", "boots", "wand"]),
            Outfit(id: "hero", name: "Superhero", sortOrder: 30, items: ["suit", "mask", "cape", "shoes"]),
        ],
        places: [
            Place(id: "workshop", name: "Workshop", sortOrder: 10, asset: "place-workshop"),
            Place(id: "castle", name: "Castle", sortOrder: 20, asset: "place-castle"),
        ],
        charms: [Charm(id: "star", name: "Star", asset: "charm-star")],
        names: ["Biscuit", "Maple", "Pudding"]
    )
}
#endif
