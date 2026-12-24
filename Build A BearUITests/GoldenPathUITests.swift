import XCTest

/// Plays the whole game once, the way the player would (docs/SPEC.md §7.2): make a friend,
/// dress it, name it, save it, come back to it, change it, and say goodbye.
///
/// The app is launched with `-uiTesting`, which gives it its own store file and calms its
/// animations. `-resetStore` empties that store; relaunching without it checks that what
/// was saved is still there.
final class GoldenPathUITests: XCTestCase {
    private var app: XCUIApplication!

    override func setUp() {
        continueAfterFailure = false
        app = XCUIApplication()
    }

    private func launch(resettingStore: Bool) {
        app.launchArguments = resettingStore ? ["-uiTesting", "-resetStore"] : ["-uiTesting"]
        app.launch()
    }

    /// Waits for an element, then taps it.
    private func tap(_ identifier: String, file: StaticString = #filePath, line: UInt = #line) {
        let element = app.descendants(matching: .any)[identifier].firstMatch
        XCTAssertTrue(element.waitForExistence(timeout: 10), "\(identifier) never appeared", file: file, line: line)
        element.tap()
    }

    private func element(_ identifier: String) -> XCUIElement {
        app.descendants(matching: .any)[identifier].firstMatch
    }

    /// The spoken description of the friend on stage, e.g. "Biscuit the Honey Bear, wearing Raincoat".
    private func plushDescription(file: StaticString = #filePath, line: UInt = #line) -> String {
        let plush = element("plush")
        XCTAssertTrue(plush.waitForExistence(timeout: 10), "no friend on stage", file: file, line: line)
        return plush.label
    }

    func testMakeDressSaveRevisitAndSayGoodbye() {
        launch(resettingStore: true)

        // Pick a friend.
        tap("home.make")
        tap("chooser.animal.bear-honey")
        tap("chooser.pick")

        // Fluff it: hold the pump until Next is offered.
        let pump = element("fluff.pump")
        XCTAssertTrue(pump.waitForExistence(timeout: 10))
        let next = element("fluff.next")
        for _ in 0..<4 where !next.isEnabled {
            pump.press(forDuration: 1.5)
        }
        XCTAssertTrue(next.isEnabled, "pumping never reached the Soft zone")
        next.tap()

        // Make a wish.
        tap("charm.star")
        tap("charm.next")

        // Dress it in one tap.
        tap("wardrobe.outfit.rainy-day")
        let dressed = plushDescription()
        for piece in ["Raincoat", "Blue Jeans", "Rain Hat", "Rainbow Umbrella"] {
            XCTAssertTrue(dressed.contains(piece), "expected \(piece) in: \(dressed)")
        }
        tap("stage.done")

        // Name it with the dice.
        tap("naming.dice")
        let field = element("naming.field")
        XCTAssertTrue(field.waitForExistence(timeout: 10))
        let name = (field.value as? String) ?? ""
        XCTAssertFalse(name.isEmpty, "the dice did not fill in a name")
        tap("naming.done")

        // Ta-da: the card is there; put the friend on the shelf.
        XCTAssertTrue(element("reveal.card").waitForExistence(timeout: 10))
        tap("reveal.save")

        // It is on the shelf under its name.
        let card = element("shelf.friend.0")
        XCTAssertTrue(card.waitForExistence(timeout: 10))
        XCTAssertEqual(card.label, name)

        // Visit it, heart it, and take its hat off.
        card.tap()
        tap("visit.heart")
        XCTAssertEqual(element("visit.heart").value as? String, "on")
        tap("visit.changeOutfit")
        tap("wardrobe.tab.hats")
        tap("wardrobe.item.rain-hat")
        XCTAssertFalse(plushDescription().contains("Rain Hat"))
        tap("stage.done")
        XCTAssertTrue(element("visit.changeOutfit").waitForExistence(timeout: 10))

        // Quit and come back: everything is as she left it.
        app.terminate()
        launch(resettingStore: false)
        tap("home.friends")
        let heart = element("shelf.heart.0")
        XCTAssertTrue(heart.waitForExistence(timeout: 10))
        XCTAssertEqual(heart.value as? String, "on")
        XCTAssertEqual(element("shelf.friend.0").label, name)
        tap("shelf.friend.0")
        let later = plushDescription()
        XCTAssertTrue(later.contains(name), "expected the name in: \(later)")
        XCTAssertTrue(later.contains("Raincoat"), "expected the raincoat in: \(later)")
        XCTAssertFalse(later.contains("Rain Hat"), "the hat came back: \(later)")

        // Say goodbye: a quick tap does nothing, holding does.
        tap("visit.goodbye")
        let goodbye = element("visit.goodbye.confirm")
        XCTAssertTrue(goodbye.waitForExistence(timeout: 10))
        goodbye.tap()
        XCTAssertTrue(goodbye.exists, "a quick tap must not delete a friend")
        goodbye.press(forDuration: 2.6)

        // The shelf is empty again.
        XCTAssertTrue(element("shelf.make").waitForExistence(timeout: 10))
        XCTAssertFalse(element("shelf.friend.0").exists)
    }
}
