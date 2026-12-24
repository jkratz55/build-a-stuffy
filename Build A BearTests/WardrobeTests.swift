import Testing
@testable import Build_A_Bear

/// The wearing rules in docs/SPEC.md §3.2.
struct WardrobeTests {
    let catalog = Catalog.fixture
    let bare = PlushieDesign(animalID: "bear")

    private func item(_ id: String) throws -> WardrobeItem {
        try #require(catalog.item(id))
    }

    private func wearing(_ ids: String...) throws -> PlushieDesign {
        try ids.reduce(bare) { design, id in
            Wardrobe.putOn(try item(id), in: design, catalog: catalog)
        }
    }

    // MARK: Rule 1 — one item per slot

    @Test func puttingOnAnItemFillsItsSlot() throws {
        let design = try wearing("tee")
        #expect(design.itemID(in: .top) == "tee")
        #expect(design.equipped.count == 1)
    }

    @Test func puttingOnASecondItemInTheSameSlotReplacesTheFirst() throws {
        let design = try wearing("tee", "coat")
        #expect(design.itemID(in: .top) == "coat")
        #expect(design.equipped.count == 1)
    }

    @Test func bothPawsCanHoldSomething() throws {
        let design = try wearing("purse", "wand")
        #expect(design.itemID(in: .heldLeft) == "purse")
        #expect(design.itemID(in: .heldRight) == "wand")
    }

    // MARK: Rule 2 — dresses versus tops and bottoms

    @Test func aDressRemovesTopAndBottom() throws {
        let design = try wearing("tee", "jeans", "shoes", "dress")
        #expect(design.itemID(in: .fullBody) == "dress")
        #expect(design.itemID(in: .top) == nil)
        #expect(design.itemID(in: .bottom) == nil)
        #expect(design.itemID(in: .feet) == "shoes")
    }

    @Test(arguments: ["tee", "jeans"])
    func aTopOrBottomRemovesTheDress(id: String) throws {
        let design = try wearing("dress", id)
        #expect(design.itemID(in: .fullBody) == nil)
        #expect(design.equipped.values.contains(id))
    }

    // MARK: Rule 3 — blocked slots

    @Test func anItemEmptiesTheSlotsItBlocks() throws {
        let design = try wearing("glasses", "helmet")
        #expect(design.itemID(in: .head) == "helmet")
        #expect(design.itemID(in: .face) == nil)
    }

    @Test func anItemInABlockedSlotRemovesTheBlocker() throws {
        let design = try wearing("helmet", "glasses")
        #expect(design.itemID(in: .face) == "glasses")
        #expect(design.itemID(in: .head) == nil)
    }

    @Test func aHatThatBlocksNothingKeepsTheGlasses() throws {
        let design = try wearing("glasses", "cap")
        #expect(design.itemID(in: .face) == "glasses")
        #expect(design.itemID(in: .head) == "cap")
    }

    // MARK: Take off and toggle

    @Test func takeOffEmptiesOnlyThatSlot() throws {
        let design = Wardrobe.takeOff(.top, in: try wearing("tee", "jeans"))
        #expect(design.itemID(in: .top) == nil)
        #expect(design.itemID(in: .bottom) == "jeans")
    }

    @Test func toggleTakesAWornItemOffAndPutsAnUnwornItemOn() throws {
        let tee = try item("tee")
        let on = Wardrobe.toggle(tee, in: bare, catalog: catalog)
        #expect(on.isWearing(tee))
        let off = Wardrobe.toggle(tee, in: on, catalog: catalog)
        #expect(off == bare)
    }

    @Test func togglingADifferentItemInTheSlotSwapsThem() throws {
        let design = Wardrobe.toggle(try item("coat"), in: try wearing("tee"), catalog: catalog)
        #expect(design.itemID(in: .top) == "coat")
    }

    // MARK: Rule 4 — outfits

    @Test func applyingAnOutfitPutsOnEveryPiece() throws {
        let outfit = try #require(catalog.outfit("rainy"))
        let design = Wardrobe.apply(outfit, to: bare, catalog: catalog)
        #expect(Set(design.equipped.values) == Set(outfit.items))
    }

    @Test func applyingAnOutfitLeavesOtherSlotsAlone() throws {
        let outfit = try #require(catalog.outfit("space"))
        let design = Wardrobe.apply(outfit, to: try wearing("tee", "skirt", "scarf", "wings", "glasses"), catalog: catalog)
        // The suit replaces the separates and the helmet blocks the glasses…
        #expect(design.itemID(in: .top) == nil)
        #expect(design.itemID(in: .bottom) == nil)
        #expect(design.itemID(in: .face) == nil)
        // …but slots the outfit does not touch are kept.
        #expect(design.itemID(in: .neck) == "scarf")
        #expect(design.itemID(in: .back) == "wings")
        #expect(Wardrobe.isValid(design, catalog: catalog))
    }

    @Test func anOutfitSkipsPiecesTheCatalogDoesNotHave() {
        let outfit = Outfit(id: "partial", name: "Partial", sortOrder: 0, items: ["tee", "no-such-item"])
        let design = Wardrobe.apply(outfit, to: bare, catalog: catalog)
        #expect(design.equipped == ["top": "tee"])
    }

    // MARK: Clear

    @Test func clearTakesEverythingOffButKeepsTheRest() throws {
        var dressed = try wearing("dress", "shoes", "cap")
        dressed.placeID = "castle"
        dressed.charmID = "star"
        dressed.fluff = .firm
        let cleared = Wardrobe.clear(dressed)
        #expect(cleared.equipped.isEmpty)
        #expect(cleared.animalID == "bear")
        #expect(cleared.placeID == "castle")
        #expect(cleared.charmID == "star")
        #expect(cleared.fluff == .firm)
    }

    // MARK: Surprise

    @Test func surpriseNeverProducesAnInvalidLook() {
        var generator = SeededGenerator(seed: 2026)
        var sawDress = false, sawSeparates = false, sawBare = false
        for _ in 0..<1000 {
            let design = Wardrobe.surprise(for: bare, catalog: catalog, using: &generator)
            #expect(Wardrobe.isValid(design, catalog: catalog))
            #expect(design.animalID == "bear")
            #expect(catalog.place(design.placeID) != nil)
            for (slotKey, itemID) in design.equipped {
                #expect(catalog.item(itemID)?.slot.rawValue == slotKey)
            }
            sawDress = sawDress || design.itemID(in: .fullBody) != nil
            sawSeparates = sawSeparates || design.itemID(in: .top) != nil
            sawBare = sawBare || design.equipped.isEmpty
        }
        #expect(sawDress && sawSeparates)
        #expect(!sawBare, "a surprise should always put something on")
    }

    @Test func surpriseIsRepeatableForTheSameSeed() {
        var first = SeededGenerator(seed: 42)
        var second = SeededGenerator(seed: 42)
        let a = Wardrobe.surprise(for: bare, catalog: catalog, using: &first)
        let b = Wardrobe.surprise(for: bare, catalog: catalog, using: &second)
        #expect(a == b)
    }

    @Test func surpriseOnAnEmptyCatalogChangesNothing() {
        var generator = SeededGenerator(seed: 1)
        let design = Wardrobe.surprise(for: bare, catalog: .empty, using: &generator)
        #expect(design == bare)
    }

    // MARK: Validity check

    @Test func isValidRejectsCombinationsTheRulesForbid() {
        var dressAndTop = bare
        dressAndTop.equipped = ["fullBody": "dress", "top": "tee"]
        #expect(!Wardrobe.isValid(dressAndTop, catalog: catalog))

        var helmetAndGlasses = bare
        helmetAndGlasses.equipped = ["head": "helmet", "face": "glasses"]
        #expect(!Wardrobe.isValid(helmetAndGlasses, catalog: catalog))

        var wrongSlot = bare
        wrongSlot.equipped = ["head": "tee"]
        #expect(!Wardrobe.isValid(wrongSlot, catalog: catalog))
    }

    @Test func isValidIgnoresContentTheCatalogDoesNotKnow() {
        var design = bare
        design.equipped = ["top": "retired-item", "tailRing": "future-item", "feet": "shoes"]
        #expect(Wardrobe.isValid(design, catalog: catalog))
    }
}
