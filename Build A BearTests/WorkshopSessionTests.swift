import Foundation
import Testing
@testable import Build_A_Bear

/// The Dressing Room's editing session (docs/SPEC.md §6.7): changes, undo, write-through.
@MainActor
struct WorkshopSessionTests {
    let store = FriendStore(inMemory: true)
    let catalog = Catalog.fixture

    private func makeSession() -> WorkshopSession {
        WorkshopSession(friend: store.createDraft(animalID: "bear"), store: store, catalog: catalog)
    }

    private func item(_ id: String) throws -> WardrobeItem {
        try #require(catalog.item(id))
    }

    @Test func startsWithTheFriendsLookAndNothingToUndo() {
        let session = makeSession()
        #expect(session.design == PlushieDesign(animalID: "bear"))
        #expect(!session.canUndo)
        #expect(!session.isWearingAnything)
    }

    @Test func everyChangeIsWrittenThroughToTheFriend() throws {
        let session = makeSession()
        session.toggle(try item("tee"))
        #expect(session.isWearing(try item("tee")))
        #expect(session.friend.design == session.design)

        session.setPlace(try #require(catalog.place("castle")))
        #expect(session.friend.design?.placeID == "castle")
    }

    @Test func undoRestoresTheExactPreviousLook() throws {
        let session = makeSession()
        session.toggle(try item("tee"))
        session.toggle(try item("jeans"))
        let before = session.design

        session.toggle(try item("dress"))   // removes both the tee and the jeans
        #expect(session.design.itemID(in: .top) == nil)

        session.undo()
        #expect(session.design == before)
        #expect(session.friend.design == before)
    }

    @Test func aWholeOutfitIsOneUndoStep() throws {
        let session = makeSession()
        session.toggle(try item("scarf"))
        let before = session.design

        let outfit = try #require(catalog.outfit("rainy"))
        session.toggle(outfit)
        #expect(session.isWearing(outfit))
        #expect(session.design.itemID(in: .neck) == "scarf")

        session.undo()
        #expect(session.design == before)
    }

    @Test func tappingAWornOutfitTakesItsPiecesOffAndLeavesTheRest() throws {
        let session = makeSession()
        session.toggle(try item("scarf"))
        let outfit = try #require(catalog.outfit("rainy"))
        session.toggle(outfit)
        session.toggle(outfit)
        #expect(session.design.equipped == ["neck": "scarf"])
    }

    @Test func anOutfitIsOnlyWornWhenEveryPieceIsOn() throws {
        let session = makeSession()
        let outfit = try #require(catalog.outfit("rainy"))
        session.toggle(outfit)
        session.toggle(try item("cap"))   // take the hat off
        #expect(!session.isWearing(outfit))
    }

    @Test func takingEverythingOffIsOneUndoStep() throws {
        let session = makeSession()
        session.toggle(try item("dress"))
        session.toggle(try item("shoes"))
        session.toggle(try item("cap"))
        let dressed = session.design

        session.clear()
        #expect(!session.isWearingAnything)
        session.undo()
        #expect(session.design == dressed)
    }

    @Test func changesThatChangeNothingAreNotRecorded() throws {
        let session = makeSession()
        session.clear()                                               // already bare
        session.setPlace(try #require(catalog.place("workshop")))     // already there
        #expect(!session.canUndo)
    }

    @Test func undoHistoryIsCapped() throws {
        let session = makeSession()
        let tee = try item("tee")
        for _ in 0..<(WorkshopSession.maxUndo + 15) {
            session.toggle(tee)
        }
        #expect(session.undoStack.count == WorkshopSession.maxUndo)

        var undone = 0
        while session.canUndo {
            session.undo()
            undone += 1
        }
        #expect(undone == WorkshopSession.maxUndo)
    }

    @Test func undoWithNoHistoryDoesNothing() {
        let session = makeSession()
        let before = session.design
        session.undo()
        #expect(session.design == before)
    }

    @Test func surpriseIsAlwaysValidAndCanBeUndone() {
        let session = makeSession()
        for _ in 0..<50 {
            session.surprise()
            #expect(Wardrobe.isValid(session.design, catalog: catalog))
        }
        #expect(session.isWearingAnything)
        while session.canUndo { session.undo() }
        // 50 surprises exceed the cap, so undo cannot reach the bare start — but every
        // step back must still be a valid look.
        #expect(Wardrobe.isValid(session.design, catalog: catalog))
    }

    @Test func aSessionOnASavedFriendStartsFromItsStoredLook() throws {
        let friend = store.createDraft(animalID: "unicorn")
        var design = try #require(friend.design)
        design.equipped = ["head": "cap", "feet": "boots"]
        store.update(friend, design: design)
        store.finish(friend)

        let session = WorkshopSession(friend: friend, store: store, catalog: catalog)
        #expect(session.design == design)
        #expect(session.isWearing(try item("cap")))
    }
}
