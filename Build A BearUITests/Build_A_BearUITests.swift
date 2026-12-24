//
//  Build_A_BearUITests.swift
//  Build A BearUITests
//
//  Created by Joseph Kratz on 12/24/26.
//

import Testing
import XCUIAutomation

@MainActor
struct Build_A_BearUITests {
    let app = XCUIApplication()

    init() {
        // UI tests must launch the application that they test.
        app.launch()
    }

    @Test func example() {
        // Use APIs like `#expect(...)` to check expected conditions.

        // XCUIAutomation Documentation
        // https://developer.apple.com/documentation/xcuiautomation

        // Swift Testing Documentation
        // https://developer.apple.com/documentation/testing
    }

}
