import Foundation
import Testing
import UIKit
@testable import Build_A_Bear

/// The M3 pieces: fluff zones, wish charms, settings, sounds and photos.
@MainActor
struct WorkshopExtrasTests {

    // MARK: Fluff zones (docs/SPEC.md §2.2, S3)

    @Test(arguments: [
        (0.0, nil), (0.2, nil), (0.33, nil),
        (0.34, FluffLevel.soft), (0.5, .soft), (0.66, .soft),
        (0.67, .cuddly), (0.8, .cuddly), (0.91, .cuddly),
        (0.92, .firm), (1.0, .firm),
    ] as [(Double, FluffLevel?)])
    func pumpProgressMapsToAZone(progress: Double, expected: FluffLevel?) {
        #expect(FluffLevel.level(forProgress: progress) == expected)
    }

    @Test func threeTapsAreNotEnoughButFourAre() {
        // Each tap adds 10%; "Next" must stay hidden until the friend is at least Soft.
        #expect(FluffLevel.level(forProgress: 0.3) == nil)
        #expect(FluffLevel.level(forProgress: 0.4) == .soft)
    }

    // MARK: Wish charms

    @Test func theBundledCatalogHasTheSixCharms() {
        let catalog = CatalogLoader.load(bundle: .main).catalog
        #expect(Set(catalog.charms.map(\.id)) == ["star", "moon", "rainbow", "flower", "butterfly", "cloud"])
        for charm in catalog.charms {
            #expect(catalog.charm(charm.id) == charm)
            #expect(UIImage(named: charm.asset) != nil, "missing art for \(charm.id)")
        }
        #expect(catalog.charm("no-such-charm") == nil)
    }

    @Test func aChosenCharmAndFluffLevelAreSavedWithTheFriend() throws {
        let store = FriendStore(inMemory: true)
        let friend = store.createDraft(animalID: "bear")
        var design = try #require(friend.design)
        design.fluff = .firm
        design.charmID = "moon"
        store.update(friend, design: design)
        store.finish(friend)

        let saved = try #require(store.savedFriends().first?.design)
        #expect(saved.fluff == .firm)
        #expect(saved.charmID == "moon")
    }

    // MARK: Settings

    private func freshDefaults() throws -> UserDefaults {
        let name = "tests-\(UUID().uuidString)"
        let defaults = try #require(UserDefaults(suiteName: name))
        defaults.removePersistentDomain(forName: name)
        return defaults
    }

    @Test func soundIsOnByDefaultAndTheChoiceIsRemembered() throws {
        let defaults = try freshDefaults()
        let settings = AppSettings(defaults: defaults)
        #expect(settings.soundEnabled)

        settings.soundEnabled = false
        #expect(!AppSettings(defaults: defaults).soundEnabled)

        settings.soundEnabled = true
        #expect(AppSettings(defaults: defaults).soundEnabled)
    }

    // MARK: Sounds

    @Test(arguments: SoundCue.allCases)
    func everySoundCueHasAFileThatLoads(cue: SoundCue) throws {
        #expect(Bundle.main.url(forResource: cue.fileName, withExtension: "wav") != nil)
        let player = SoundPlayer(settings: AppSettings(defaults: try freshDefaults()))
        #expect(player.isAvailable(cue))
    }

    @Test func playingNeverFailsEvenWhenSoundIsOffOrFilesAreMissing() throws {
        let settings = AppSettings(defaults: try freshDefaults())
        // A bundle with no sound files in it stands in for "the files are missing".
        let silent = SoundPlayer(settings: settings, bundle: Bundle(for: NSObject.self))
        #expect(!silent.isAvailable(.tap))
        silent.play(.tap)
        silent.startLoop(.fluff)
        silent.stopLoop(.fluff)

        settings.soundEnabled = false
        let muted = SoundPlayer(settings: settings)
        muted.play(.tada)
        muted.startLoop(.fluff)
        muted.stopLoop(.fluff)
    }

    // MARK: Photos

    @Test func aPictureIsRenderedAtTheSavedSize() throws {
        let catalog = CatalogLoader.load(bundle: .main).catalog
        let animal = try #require(catalog.animals.first)
        let image = try #require(PhotoExporter.render(
            design: PlushieDesign(animalID: animal.id), name: "Biscuit", catalog: catalog))
        #expect(image.size.width * image.scale == PhotoExporter.pixelSize.width)
        #expect(image.size.height * image.scale == PhotoExporter.pixelSize.height)
    }

    // MARK: The longer creation flow

    @Test func theSteppingStonesCoverTheWholeFlowInOrder() {
        #expect(StepStones.Step.allCases == [.pick, .fluff, .wish, .dress, .name])
    }
}
