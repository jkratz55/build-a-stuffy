import CoreGraphics
import Foundation
import Testing
@testable import Build_A_Bear

/// Catalog loading and validation in docs/SPEC.md §6.4.
struct CatalogTests {

    // MARK: The real, bundled catalog

    @Test func theBundledCatalogHasNoProblems() {
        let (catalog, issues) = CatalogLoader.load(bundle: .main)
        #expect(issues.isEmpty, "\(issues.map(\.description).joined(separator: "\n"))")
        #expect(!catalog.animals.isEmpty)
        #expect(catalog.place(PlushieDesign.defaultPlaceID) != nil)
        #expect(catalog.names.count >= 40)
    }

    @Test func theBundledCatalogHasSomethingForEverySlot() {
        let (catalog, _) = CatalogLoader.load(bundle: .main)
        for slot in Slot.allCases {
            #expect(!catalog.items(in: slot).isEmpty, "no item for \(slot.rawValue)")
        }
    }

    @Test func everyBundledOutfitCanBePutOnEveryAnimal() {
        let (catalog, _) = CatalogLoader.load(bundle: .main)
        for animal in catalog.animals {
            for outfit in catalog.outfits {
                let design = Wardrobe.apply(outfit, to: PlushieDesign(animalID: animal.id), catalog: catalog)
                #expect(Set(design.equipped.values) == Set(outfit.items), "\(outfit.id) on \(animal.id)")
            }
        }
    }

    // MARK: Loading files

    /// Writes files into a fresh temporary directory, runs `body`, then removes the directory.
    private func withCatalogDirectory<Result>(
        _ files: [String: String],
        _ body: (URL) throws -> Result
    ) throws -> Result {
        let directory = FileManager.default.temporaryDirectory
            .appendingPathComponent("catalog-tests-\(UUID().uuidString)")
        defer { try? FileManager.default.removeItem(at: directory) }
        for (path, contents) in files {
            let url = directory.appendingPathComponent(path)
            try FileManager.default.createDirectory(at: url.deletingLastPathComponent(), withIntermediateDirectories: true)
            try Data(contents.utf8).write(to: url)
        }
        return try body(directory)
    }

    private let validFiles: [String: String] = [
        "animals/bear.animal.json": #"{"id":"bear","name":"Bear","sortOrder":10,"layers":{"back":null,"body":"bear-body","head":"bear-head","front":null}}"#,
        "items/tee.item.json": #"{"id":"tee","name":"Tee","slot":"top","sortOrder":10,"layers":[{"asset":"tee"}]}"#,
        "items/cape.item.json": #"{"id":"cape","name":"Cape","slot":"back","sortOrder":20,"layers":[{"asset":"cape-back"},{"asset":"cape-clasp","band":"neck"}],"blocks":[],"thumbnailCrop":[100,600,800,800]}"#,
        "outfits/hero.outfit.json": #"{"id":"hero","name":"Hero","sortOrder":10,"items":["tee","cape"]}"#,
        "places/workshop.place.json": #"{"id":"workshop","name":"Workshop","sortOrder":10,"asset":"place-workshop"}"#,
        "charms.json": #"[{"id":"star","name":"Star","asset":"charm-star"}]"#,
        "names.json": #"["Biscuit", " Maple ", "Biscuit", ""]"#,
        "unrelated.json": #"{"not":"catalog content"}"#,
    ]

    @Test func loadsEveryKindOfFileFromNestedFolders() throws {
        let (catalog, issues) = try withCatalogDirectory(validFiles) {
            CatalogLoader.load(directory: $0, assetExists: { _ in true })
        }
        #expect(issues.isEmpty, "\(issues)")
        #expect(catalog.animals.map(\.id) == ["bear"])
        #expect(catalog.items.map(\.id) == ["tee", "cape"])
        #expect(catalog.outfits.map(\.id) == ["hero"])
        #expect(catalog.places.map(\.id) == ["workshop"])
        #expect(catalog.charms.map(\.id) == ["star"])
        // Names are trimmed and de-duplicated; blanks are dropped.
        #expect(catalog.names == ["Biscuit", "Maple"])
    }

    @Test func loadsTheSameContentWhenTheBuildFlattensFolders() throws {
        let flattened = Dictionary(uniqueKeysWithValues: validFiles.map { path, contents in
            (URL(fileURLWithPath: path).lastPathComponent, contents)
        })
        let (catalog, issues) = try withCatalogDirectory(flattened) {
            CatalogLoader.load(directory: $0, assetExists: { _ in true })
        }
        #expect(issues.isEmpty, "\(issues)")
        #expect(catalog.items.count == 2)
        #expect(catalog.outfits.count == 1)
    }

    @Test func optionalItemFieldsDefault() throws {
        let (catalog, _) = try withCatalogDirectory(validFiles) {
            CatalogLoader.load(directory: $0, assetExists: { _ in true })
        }
        let tee = try #require(catalog.item("tee"))
        #expect(tee.blocks.isEmpty)
        #expect(tee.cropRect == Slot.top.defaultThumbnailCrop)
        #expect(tee.band(for: tee.layers[0]) == .top)

        let cape = try #require(catalog.item("cape"))
        #expect(cape.cropRect == CGRect(x: 100, y: 600, width: 800, height: 800))
        #expect(cape.layers.map { cape.band(for: $0) } == [.back, .neck])
    }

    @Test(arguments: [
        ("not json at all", "broken.item.json"),
        (#"{"id":"x","name":"X","slot":"top","layers":[{"asset":"x"}]}"#, "sortOrder"),
        (#"{"id":"x","name":"X","slot":"tail","sortOrder":1,"layers":[{"asset":"x"}]}"#, "slot"),
        (#"{"id":"x","name":"X","slot":"top","sortOrder":1,"layers":[{"asset":"x","band":"sideways"}]}"#, "band"),
        (#"{"id":"x","name":"X","slot":"top","sortOrder":"first","layers":[{"asset":"x"}]}"#, "sortOrder"),
    ])
    func aMalformedFileIsReportedAndSkipped(contents: String, expectedMention: String) throws {
        var files = validFiles
        files["items/broken.item.json"] = contents
        let (catalog, issues) = try withCatalogDirectory(files) {
            CatalogLoader.load(directory: $0, assetExists: { _ in true })
        }
        #expect(issues.count == 1)
        #expect(issues.first?.source == "broken.item.json")
        #expect(issues.first?.description.contains(expectedMention) == true, "\(issues)")
        // Everything else still loads.
        #expect(catalog.items.map(\.id) == ["tee", "cape"])
        #expect(catalog.item("x") == nil)
    }

    // MARK: Validation

    private func tee(_ id: String = "tee", slot: Slot = .top, asset: String? = nil) -> WardrobeItem {
        WardrobeItem(id: id, name: id, slot: slot, layers: [ItemLayer(asset: asset ?? id)])
    }

    private func validate(_ raw: RawCatalog, missingAssets: Set<String> = []) -> (catalog: Catalog, issues: [CatalogIssue]) {
        CatalogValidator.validate(raw) { !missingAssets.contains($0) }
    }

    @Test func duplicateIDsKeepTheFirst() {
        var raw = RawCatalog()
        raw.items = [
            WardrobeItem(id: "tee", name: "First", slot: .top, layers: [ItemLayer(asset: "a")]),
            WardrobeItem(id: "tee", name: "Second", slot: .top, layers: [ItemLayer(asset: "b")]),
        ]
        let (catalog, issues) = validate(raw)
        #expect(catalog.items.map(\.name) == ["First"])
        #expect(issues.map(\.source) == ["item tee"])
    }

    @Test func entitiesWithMissingAssetsAreDropped() {
        var raw = RawCatalog()
        raw.animals = [Animal(id: "bear", name: "Bear", sortOrder: 0,
                              layers: AnimalLayers(back: nil, body: "bear-body", head: "bear-head", front: "bear-front"))]
        raw.items = [tee("tee"), tee("coat")]
        raw.places = [Place(id: "workshop", name: "Workshop", sortOrder: 0, asset: "place-workshop")]
        raw.charms = [Charm(id: "star", name: "Star", asset: "charm-star")]
        let (catalog, issues) = validate(raw, missingAssets: ["bear-front", "coat", "place-workshop", "charm-star"])
        #expect(catalog.animals.isEmpty)
        #expect(catalog.items.map(\.id) == ["tee"])
        #expect(catalog.places.isEmpty)
        #expect(catalog.charms.isEmpty)
        #expect(Set(issues.map(\.source)) == ["animal bear", "item coat", "place workshop", "charm star"])
    }

    @Test func invalidItemsAreDropped() {
        var raw = RawCatalog()
        raw.items = [
            WardrobeItem(id: "no-layers", name: "", slot: .top, layers: []),
            WardrobeItem(id: "self-block", name: "", slot: .head, layers: [ItemLayer(asset: "a")], blocks: [.head]),
            WardrobeItem(id: "redundant-block", name: "", slot: .fullBody, layers: [ItemLayer(asset: "a")], blocks: [.top]),
            WardrobeItem(id: "bad-crop", name: "", slot: .top, layers: [ItemLayer(asset: "a")], thumbnailCrop: [1, 2, 3]),
            WardrobeItem(id: "empty-crop", name: "", slot: .top, layers: [ItemLayer(asset: "a")], thumbnailCrop: [1, 2, 0, 5]),
            tee("fine"),
        ]
        let (catalog, issues) = validate(raw)
        #expect(catalog.items.map(\.id) == ["fine"])
        #expect(Set(issues.map(\.source)) == ["item no-layers", "item self-block", "item redundant-block", "item bad-crop", "item empty-crop"])
    }

    @Test func invalidOutfitsAreDropped() {
        var raw = RawCatalog()
        raw.items = [
            tee("tee"), tee("coat"), tee("jeans", slot: .bottom), tee("dress", slot: .fullBody),
            tee("glasses", slot: .face),
            WardrobeItem(id: "helmet", name: "", slot: .head, layers: [ItemLayer(asset: "a")], blocks: [.face]),
        ]
        raw.outfits = [
            Outfit(id: "fine", name: "", sortOrder: 0, items: ["tee", "jeans", "glasses"]),
            Outfit(id: "empty", name: "", sortOrder: 0, items: []),
            Outfit(id: "unknown-item", name: "", sortOrder: 0, items: ["tee", "ghost"]),
            Outfit(id: "two-tops", name: "", sortOrder: 0, items: ["tee", "coat"]),
            Outfit(id: "dress-and-top", name: "", sortOrder: 0, items: ["dress", "tee"]),
            Outfit(id: "dress-and-bottom", name: "", sortOrder: 0, items: ["dress", "jeans"]),
            Outfit(id: "blocked", name: "", sortOrder: 0, items: ["helmet", "glasses"]),
        ]
        let (catalog, issues) = validate(raw)
        #expect(catalog.outfits.map(\.id) == ["fine"])
        #expect(Set(issues.map(\.source)) == [
            "outfit empty", "outfit unknown-item", "outfit two-tops", "outfit dress-and-top",
            "outfit dress-and-bottom", "outfit blocked",
        ])
    }

    @Test func anOutfitThatUsesADroppedItemIsDroppedToo() {
        var raw = RawCatalog()
        raw.items = [tee("tee"), tee("coat", slot: .bottom)]
        raw.outfits = [Outfit(id: "look", name: "", sortOrder: 0, items: ["tee", "coat"])]
        let (catalog, issues) = validate(raw, missingAssets: ["coat"])
        #expect(catalog.outfits.isEmpty)
        #expect(issues.map(\.source) == ["item coat", "outfit look"])
    }

    @Test func aMissingDefaultPlaceIsReported() {
        var raw = RawCatalog()
        raw.places = [Place(id: "castle", name: "Castle", sortOrder: 0, asset: "place-castle")]
        let (catalog, issues) = validate(raw)
        #expect(catalog.places.count == 1)
        #expect(issues.map(\.source) == ["places"])
    }

    // MARK: Lookups

    @Test func entitiesAreSortedBySortOrderThenID() {
        let catalog = Catalog(items: [
            WardrobeItem(id: "b", name: "", slot: .top, sortOrder: 20, layers: []),
            WardrobeItem(id: "z", name: "", slot: .top, sortOrder: 10, layers: []),
            WardrobeItem(id: "a", name: "", slot: .top, sortOrder: 20, layers: []),
        ])
        #expect(catalog.items.map(\.id) == ["z", "a", "b"])
    }

    @Test func wardrobeTabsShowTheRightSlots() {
        let catalog = Catalog.fixture
        #expect(Set(catalog.items(in: .hold).map(\.slot)) == [.heldLeft, .heldRight])
        #expect(catalog.items(in: .dresses).allSatisfy { $0.slot == .fullBody })
        #expect(catalog.items(in: .outfits).isEmpty)
        #expect(catalog.items(in: .places).isEmpty)
        // Every item appears in exactly one tab.
        let shown = WardrobeCategory.allCases.flatMap { catalog.items(in: $0) }
        #expect(shown.count == catalog.items.count)
        for item in catalog.items {
            #expect(item.slot.category.slots.contains(item.slot))
        }
    }

    @Test func theFixtureCatalogIsItselfValid() {
        let fixture = Catalog.fixture
        let raw = RawCatalog(animals: fixture.animals, items: fixture.items, outfits: fixture.outfits,
                             places: fixture.places, charms: fixture.charms, names: fixture.names)
        let (catalog, issues) = validate(raw)
        #expect(issues.isEmpty, "\(issues)")
        #expect(catalog.items.count == fixture.items.count)
        #expect(catalog.outfits.count == fixture.outfits.count)
    }
}
