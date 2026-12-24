import Foundation
import Testing
@testable import Build_A_Bear

/// The saved-design format in docs/SPEC.md §6.5. These tests guard backward compatibility.
struct PlushieDesignTests {

    private func decode(_ json: String) throws -> PlushieDesign {
        try JSONDecoder().decode(PlushieDesign.self, from: Data(json.utf8))
    }

    @Test func roundTripsThroughJSON() throws {
        let original = PlushieDesign(
            animalID: "bear-honey",
            equipped: ["top": "rainbow-tee", "heldLeft": "purse"],
            placeID: "castle",
            charmID: "star",
            fluff: .soft
        )
        let data = try JSONEncoder().encode(original)
        #expect(try JSONDecoder().decode(PlushieDesign.self, from: data) == original)
    }

    @Test func equippedIsStoredAsAPlainJSONObject() throws {
        let design = PlushieDesign(animalID: "bear-honey", equipped: ["top": "rainbow-tee"])
        let object = try JSONSerialization.jsonObject(with: JSONEncoder().encode(design)) as? [String: Any]
        #expect(object?["equipped"] as? [String: String] == ["top": "rainbow-tee"])
        #expect(object?["schemaVersion"] as? Int == PlushieDesign.currentSchemaVersion)
    }

    @Test func missingOptionalFieldsGetDefaults() throws {
        let design = try decode(#"{"animalID": "bear-honey"}"#)
        #expect(design.animalID == "bear-honey")
        #expect(design.equipped.isEmpty)
        #expect(design.placeID == PlushieDesign.defaultPlaceID)
        #expect(design.charmID == nil)
        #expect(design.fluff == .cuddly)
        #expect(design.schemaVersion == 1)
    }

    @Test func unknownSlotsAndFieldsFromANewerVersionAreTolerated() throws {
        let design = try decode("""
            {
              "schemaVersion": 7,
              "animalID": "bear-honey",
              "equipped": {"head": "crown", "tailRing": "gold-ring"},
              "fluff": "extra-squishy",
              "futureField": {"anything": true}
            }
            """)
        #expect(design.schemaVersion == 7)
        #expect(design.itemID(in: .head) == "crown")
        // Unknown slots are kept so re-saving from an old build does not lose them.
        #expect(design.equipped["tailRing"] == "gold-ring")
        #expect(design.fluff == .cuddly)
    }

    @Test func aDesignWithoutAnAnimalDoesNotDecode() {
        #expect(throws: DecodingError.self) {
            try decode(#"{"equipped": {}}"#)
        }
    }

    @Test func isWearingMatchesOnBothSlotAndItem() {
        let tee = WardrobeItem(id: "tee", name: "Tee", slot: .top, layers: [ItemLayer(asset: "tee")])
        let coat = WardrobeItem(id: "coat", name: "Coat", slot: .top, layers: [ItemLayer(asset: "coat")])
        let design = PlushieDesign(animalID: "bear", equipped: ["top": "tee"])
        #expect(design.isWearing(tee))
        #expect(!design.isWearing(coat))
    }

    @Test(arguments: FluffLevel.allCases)
    func softerFriendsSquishMore(level: FluffLevel) {
        #expect(level.squishAmplitude > 0)
        #expect(FluffLevel.soft.squishAmplitude > FluffLevel.cuddly.squishAmplitude)
        #expect(FluffLevel.cuddly.squishAmplitude > FluffLevel.firm.squishAmplitude)
    }
}
