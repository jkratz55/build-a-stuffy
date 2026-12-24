import Foundation
import Testing
import UIKit
@testable import Build_A_Bear

/// Saving friends (docs/SPEC.md §6.6), against a throw-away in-memory store.
@MainActor
struct FriendStoreTests {
    let store = FriendStore(inMemory: true)
    let catalog = Catalog.fixture

    @discardableResult
    private func finishedFriend(_ name: String = "Biscuit", animal: String = "bear", at date: Date = .now) -> SavedFriend {
        let friend = store.createDraft(animalID: animal, now: date)
        store.rename(friend, to: name, now: date)
        store.finish(friend, now: date)
        return friend
    }

    // MARK: Making a friend

    @Test func anInMemoryStoreIsNotReportedAsBroken() {
        #expect(!store.isTemporary)
    }

    @Test func aNewDraftIsFoundAsTheCurrentDraftAndNotOnTheShelf() {
        let draft = store.createDraft(animalID: "bear")
        #expect(draft.isDraft)
        #expect(draft.design?.animalID == "bear")
        #expect(store.currentDraft()?.id == draft.id)
        #expect(store.savedFriends().isEmpty)
    }

    @Test func thereIsOnlyEverOneDraft() {
        let firstID = store.createDraft(animalID: "bear").id
        let second = store.createDraft(animalID: "unicorn")
        #expect(store.currentDraft()?.id == second.id)
        #expect(store.friend(id: firstID) == nil)
    }

    @Test func startingANewDraftDoesNotTouchFinishedFriends() {
        let saved = finishedFriend()
        store.createDraft(animalID: "unicorn")
        store.createDraft(animalID: "bear")
        #expect(store.savedFriends().map(\.id) == [saved.id])
    }

    @Test func theWholeJourneyFromDraftToShelf() throws {
        let friend = store.createDraft(animalID: "bear")
        var design = try #require(friend.design)
        design = Wardrobe.putOn(try #require(catalog.item("tee")), in: design, catalog: catalog)
        design.placeID = "castle"
        store.update(friend, design: design)
        store.rename(friend, to: "Maple")
        store.finish(friend)
        store.flush()

        #expect(store.currentDraft() == nil)
        let saved = try #require(store.savedFriends().first)
        #expect(saved.id == friend.id)
        #expect(saved.name == "Maple")
        #expect(!saved.isDraft)
        #expect(saved.design == design)
    }

    @Test func finishingSetsTheMadeOnDate() {
        let started = Date(timeIntervalSinceReferenceDate: 1_000)
        let finished = Date(timeIntervalSinceReferenceDate: 9_000)
        let friend = store.createDraft(animalID: "bear", now: started)
        store.finish(friend, now: finished)
        #expect(friend.createdAt == finished)
    }

    @Test func shelfIsNewestFirst() {
        let older = finishedFriend("Older", at: Date(timeIntervalSinceReferenceDate: 100))
        let newer = finishedFriend("Newer", at: Date(timeIntervalSinceReferenceDate: 200))
        #expect(store.savedFriends().map(\.id) == [newer.id, older.id])
    }

    // MARK: Changing a friend

    @Test func updatingTheLookMovesTheUpdatedDate() throws {
        let friend = finishedFriend(at: Date(timeIntervalSinceReferenceDate: 100))
        var design = try #require(friend.design)
        design.fluff = .soft
        let later = Date(timeIntervalSinceReferenceDate: 500)
        store.update(friend, design: design, now: later)
        #expect(friend.design?.fluff == .soft)
        #expect(friend.updatedAt == later)
        #expect(friend.createdAt == Date(timeIntervalSinceReferenceDate: 100))
    }

    @Test func favoriteTogglesAndSticks() {
        let friend = finishedFriend()
        #expect(!friend.isFavorite)
        store.toggleFavorite(friend)
        #expect(store.friend(id: friend.id)?.isFavorite == true)
        store.toggleFavorite(friend)
        #expect(store.friend(id: friend.id)?.isFavorite == false)
    }

    @Test(arguments: [
        ("  Maple  ", "Maple"),
        ("Sir Fluffington The Magnificent", "Sir Fluffington The"),
        ("🐻🐻🐻🐻🐻🐻🐻🐻🐻🐻🐻🐻🐻🐻🐻🐻🐻🐻🐻🐻🐻🐻", "🐻🐻🐻🐻🐻🐻🐻🐻🐻🐻🐻🐻🐻🐻🐻🐻🐻🐻🐻🐻"),
        ("   ", ""),
        ("Tater Tot", "Tater Tot"),
    ])
    func namesAreTrimmedAndLimited(typed: String, expected: String) {
        #expect(FriendStore.cleanName(typed) == expected)
        #expect(FriendStore.cleanName(typed).count <= FriendStore.maxNameLength)
    }

    // MARK: Twins

    @Test func aTwinIsAnIndependentFinishedCopy() throws {
        let original = finishedFriend("Biscuit")
        let originalDesign = try #require(original.design)
        store.setThumbnail(Data([1, 2, 3]), for: original)

        let twin = store.duplicate(original)
        #expect(twin.id != original.id)
        #expect(twin.name == "Biscuit")
        #expect(!twin.isDraft)
        #expect(!twin.isFavorite)
        #expect(twin.design == originalDesign)
        #expect(twin.thumbnailPNG == Data([1, 2, 3]))

        var changed = originalDesign
        changed.equipped = ["top": "tee"]
        store.update(twin, design: changed)
        store.rename(twin, to: "Maple")
        #expect(original.design == originalDesign)
        #expect(original.name == "Biscuit")
        #expect(store.savedFriends().count == 2)
    }

    // MARK: Removing

    @Test func deletingRemovesOnlyThatFriend() {
        let keep = finishedFriend("Keep")
        let goodbye = finishedFriend("Goodbye")
        let goodbyeID = goodbye.id
        store.delete(goodbye)
        #expect(store.savedFriends().map(\.id) == [keep.id])
        #expect(store.friend(id: goodbyeID) == nil)
    }

    @Test func deleteAllEmptiesTheShelfAndTheDraft() {
        finishedFriend("One")
        finishedFriend("Two")
        store.createDraft(animalID: "bear")
        store.deleteAll()
        #expect(store.savedFriends().isEmpty)
        #expect(store.currentDraft() == nil)
    }

    @Test func onlyOldDraftsArePurged() {
        let now = Date(timeIntervalSinceReferenceDate: 10_000_000)
        let day: TimeInterval = 86_400
        let oldFriend = finishedFriend("Old but finished", at: now - 90 * day)

        let staleDraftID = store.createDraft(animalID: "bear", now: now - 31 * day).id
        store.purgeStaleDrafts(now: now)
        #expect(store.friend(id: staleDraftID) == nil)
        #expect(store.friend(id: oldFriend.id) != nil)

        let freshDraft = store.createDraft(animalID: "bear", now: now - 29 * day)
        store.purgeStaleDrafts(now: now)
        #expect(store.currentDraft()?.id == freshDraft.id)
    }

    // MARK: Old and damaged data

    @Test func aFriendWithUnreadableDataIsStillDrawable() {
        let friend = finishedFriend()
        friend.designJSON = Data("not json".utf8)
        #expect(friend.design == nil)
        let repaired = friend.design(in: catalog)
        #expect(repaired.animalID == "bear")
        #expect(repaired.placeID == "workshop")
    }

    @Test func retiredContentFallsBackWithoutLosingTheRest() throws {
        let friend = finishedFriend(animal: "retired-animal")
        var design = try #require(friend.design)
        design.placeID = "retired-place"
        design.equipped = ["top": "tee", "head": "retired-hat"]
        store.update(friend, design: design)

        let repaired = friend.design(in: catalog)
        #expect(repaired.animalID == "bear")
        #expect(repaired.placeID == "workshop")
        // Items are left alone; unknown ones are just not drawn.
        #expect(repaired.equipped == ["top": "tee", "head": "retired-hat"])
        // The stored data is not rewritten by reading it.
        #expect(friend.design?.animalID == "retired-animal")
    }

    // MARK: Shelf pictures

    @Test func aShelfPictureIsRenderedAtTheStoredSize() throws {
        let bundled = CatalogLoader.load(bundle: .main).catalog
        let animal = try #require(bundled.animals.first)
        let friend = finishedFriend(animal: animal.id)
        store.refreshThumbnail(for: friend, catalog: bundled)

        let data = try #require(friend.thumbnailPNG)
        let image = try #require(UIImage(data: data))
        #expect(image.size.width * image.scale == FriendPortrait.pixelSize.width)
        #expect(image.size.height * image.scale == FriendPortrait.pixelSize.height)
    }
}
