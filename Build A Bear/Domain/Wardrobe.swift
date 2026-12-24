import Foundation

/// The rules for what can be worn together (docs/SPEC.md §3.2). Every function is pure:
/// it takes a design and returns a new one. Conflicts are always resolved by taking the
/// older item off — nothing here can fail.
nonisolated enum Wardrobe {

    /// Puts an item on, removing anything it cannot be worn with.
    static func putOn(_ item: WardrobeItem, in design: PlushieDesign, catalog: Catalog) -> PlushieDesign {
        var result = design
        // Rule 2: dresses and (top, bottom) are mutually exclusive.
        for slot in item.slot.exclusiveWith {
            result.equipped[slot.rawValue] = nil
        }
        // Rule 3a: the new item empties the slots it blocks.
        for slot in item.blocks {
            result.equipped[slot.rawValue] = nil
        }
        // Rule 3b: anything already worn that blocks the new item's slot comes off.
        for (slotKey, wornID) in result.equipped {
            if let worn = catalog.item(wornID), worn.blocks.contains(item.slot) {
                result.equipped[slotKey] = nil
            }
        }
        // Rule 1: one item per slot.
        result.equipped[item.slot.rawValue] = item.id
        return result
    }

    /// Empties a slot.
    static func takeOff(_ slot: Slot, in design: PlushieDesign) -> PlushieDesign {
        var result = design
        result.equipped[slot.rawValue] = nil
        return result
    }

    /// Takes the item off if it is worn, otherwise puts it on.
    static func toggle(_ item: WardrobeItem, in design: PlushieDesign, catalog: Catalog) -> PlushieDesign {
        if design.isWearing(item) {
            takeOff(item.slot, in: design)
        } else {
            putOn(item, in: design, catalog: catalog)
        }
    }

    /// Puts on every piece of an outfit and leaves all other slots alone (rule 4).
    static func apply(_ outfit: Outfit, to design: PlushieDesign, catalog: Catalog) -> PlushieDesign {
        catalog.items(of: outfit).reduce(design) { partial, item in
            putOn(item, in: partial, catalog: catalog)
        }
    }

    /// Takes everything off. The animal, place, charm and fluff are kept.
    static func clear(_ design: PlushieDesign) -> PlushieDesign {
        var result = design
        result.equipped = [:]
        return result
    }

    /// A random complete look: either a whole outfit, or a random pick per slot, plus a
    /// random place. The result always satisfies `isValid`.
    static func surprise(
        for design: PlushieDesign,
        catalog: Catalog,
        using rng: inout some RandomNumberGenerator
    ) -> PlushieDesign {
        var result = clear(design)

        if Bool.random(using: &rng), let outfit = catalog.outfits.randomElement(using: &rng) {
            result = apply(outfit, to: result, catalog: catalog)
        } else {
            func wearRandom(_ slot: Slot) {
                if let item = catalog.items(in: slot).randomElement(using: &rng) {
                    result = putOn(item, in: result, catalog: catalog)
                }
            }
            let hasDress = !catalog.items(in: .fullBody).isEmpty
            let hasSeparates = !catalog.items(in: .top).isEmpty || !catalog.items(in: .bottom).isEmpty
            if hasDress && (!hasSeparates || Bool.random(using: &rng)) {
                wearRandom(.fullBody)
            } else {
                wearRandom(.top)
                wearRandom(.bottom)
            }
            for slot in [Slot.feet, .head, .face, .neck, .heldLeft, .heldRight, .back] {
                if Double.random(in: 0..<1, using: &rng) < 0.6 {
                    wearRandom(slot)
                }
            }
        }

        if let place = catalog.places.randomElement(using: &rng) {
            result.placeID = place.id
        }
        return result
    }

    /// Checks a design against the wearing rules. Items the catalog does not know are
    /// ignored, because saved designs may outlive the content they refer to.
    static func isValid(_ design: PlushieDesign, catalog: Catalog) -> Bool {
        var worn: [Slot: WardrobeItem] = [:]
        for (slotKey, itemID) in design.equipped {
            guard let slot = Slot(rawValue: slotKey), let item = catalog.item(itemID) else { continue }
            guard item.slot == slot else { return false }
            worn[slot] = item
        }
        for (slot, item) in worn {
            if slot.exclusiveWith.contains(where: { worn[$0] != nil }) { return false }
            if item.blocks.contains(where: { worn[$0] != nil }) { return false }
        }
        return true
    }
}

/// A small deterministic random number generator (SplitMix64) for repeatable surprises in
/// tests, previews and the debug contact sheet.
nonisolated struct SeededGenerator: RandomNumberGenerator, Sendable {
    private var state: UInt64

    init(seed: UInt64) {
        state = seed
    }

    mutating func next() -> UInt64 {
        state &+= 0x9E37_79B9_7F4A_7C15
        var z = state
        z = (z ^ (z >> 30)) &* 0xBF58_476D_1CE4_E5B9
        z = (z ^ (z >> 27)) &* 0x94D0_49BB_1331_11EB
        return z ^ (z >> 31)
    }
}
