import Testing
@testable import Build_A_Bear

/// Layer ordering in docs/SPEC.md §4.4.
struct LayerResolverTests {
    let catalog = Catalog.fixture

    private func design(animal: String = "bear", _ equipped: [Slot: String]) -> PlushieDesign {
        PlushieDesign(
            animalID: animal,
            equipped: Dictionary(uniqueKeysWithValues: equipped.map { ($0.key.rawValue, $0.value) })
        )
    }

    @Test func bandsAreOrderedAsInTheSpec() {
        let expected: [(Band, Int)] = [
            (.back, 10), (.animalBack, 20), (.animalBody, 30), (.feet, 40), (.bottom, 50), (.top, 60),
            (.fullBody, 70), (.neck, 80), (.animalHead, 90), (.face, 100), (.head, 110),
            (.animalFront, 120), (.held, 130),
        ]
        #expect(expected.count == Band.allCases.count)
        for (band, order) in expected {
            #expect(band.zOrder == order)
        }
        #expect(Band.allCases.sorted() == expected.map(\.0))
    }

    @Test func aBareAnimalIsBackThenBodyThenHead() {
        let layers = LayerResolver.layers(for: design([:]), catalog: catalog)
        #expect(layers.map(\.asset) == ["bear-back", "bear-body", "bear-head"])
        #expect(layers.map(\.band) == [.animalBack, .animalBody, .animalHead])
    }

    @Test func optionalAnimalLayersAreIncludedOnlyWhenPresent() {
        let layers = LayerResolver.layers(for: design(animal: "unicorn", [:]), catalog: catalog)
        #expect(layers.map(\.asset) == ["unicorn-body", "unicorn-head", "unicorn-front"])
    }

    @Test func aFullyDressedFriendIsSortedBackToFront() {
        let layers = LayerResolver.layers(
            for: design([
                .head: "cap", .face: "glasses", .neck: "scarf", .top: "tee", .bottom: "jeans",
                .feet: "shoes", .heldLeft: "purse", .heldRight: "wand", .back: "wings",
            ]),
            catalog: catalog
        )
        #expect(layers.map(\.asset) == [
            "wings", "bear-back", "bear-body", "shoes", "jeans", "tee", "scarf",
            "bear-head", "glasses", "cap", "purse", "wand",
        ])
        #expect(layers.map(\.band) == layers.map(\.band).sorted())
    }

    @Test func theHeadSitsAboveBodyClothesAndBelowHats() throws {
        let layers = LayerResolver.layers(for: design([.fullBody: "dress", .head: "cap"]), catalog: catalog)
        let assets = layers.map(\.asset)
        let dress = try #require(assets.firstIndex(of: "dress"))
        let head = try #require(assets.firstIndex(of: "bear-head"))
        let cap = try #require(assets.firstIndex(of: "cap"))
        #expect(dress < head)
        #expect(head < cap)
    }

    @Test func anAnimalFrontLayerShowsOverHeadwear() throws {
        let layers = LayerResolver.layers(for: design(animal: "unicorn", [.head: "cap"]), catalog: catalog)
        let assets = layers.map(\.asset)
        #expect(try #require(assets.firstIndex(of: "cap")) < (try #require(assets.firstIndex(of: "unicorn-front"))))
    }

    @Test func aMultiLayerItemContributesToEachOfItsBands() throws {
        let layers = LayerResolver.layers(for: design([.back: "cape", .top: "tee"]), catalog: catalog)
        #expect(layers.map(\.asset) == ["cape-back", "bear-back", "bear-body", "tee", "cape-clasp", "bear-head"])
        let clasp = try #require(layers.first { $0.asset == "cape-clasp" })
        #expect(clasp.band == .neck)
    }

    @Test func unknownItemsAreSkipped() {
        let layers = LayerResolver.layers(for: design([.top: "retired-item", .feet: "shoes"]), catalog: catalog)
        #expect(layers.map(\.asset) == ["bear-back", "bear-body", "shoes", "bear-head"])
    }

    @Test func anUnknownAnimalStillDrawsItsClothes() {
        let layers = LayerResolver.layers(for: design(animal: "retired-animal", [.top: "tee"]), catalog: catalog)
        #expect(layers.map(\.asset) == ["tee"])
    }

    @Test func layerIDsAreUniqueSoViewsCanAnimateThem() {
        let layers = LayerResolver.layers(
            for: design([.back: "cape", .fullBody: "suit", .head: "helmet", .heldLeft: "purse", .heldRight: "wand"]),
            catalog: catalog
        )
        #expect(Set(layers.map(\.id)).count == layers.count)
    }

    @Test func itemsOnTheirOwnAreSortedByBand() throws {
        let cape = try #require(catalog.item("cape"))
        let tee = try #require(catalog.item("tee"))
        let layers = LayerResolver.layers(for: [tee, cape])
        #expect(layers.map(\.asset) == ["cape-back", "tee", "cape-clasp"])
    }
}
