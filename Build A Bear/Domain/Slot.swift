import Foundation
import CoreGraphics

// Domain types are `nonisolated`: they are pure values with no UI state, so they can be used
// from tests and background code without hopping to the main actor (the app target defaults
// to main-actor isolation).

/// A place on a friend where exactly one item can be worn. See docs/SPEC.md §3.2.
nonisolated enum Slot: String, Codable, CaseIterable, Hashable, Sendable {
    case head, face, neck, top, bottom, fullBody, feet, heldLeft, heldRight, back

    /// The z-order band an item in this slot is drawn in unless its layer says otherwise.
    var band: Band {
        switch self {
        case .head: .head
        case .face: .face
        case .neck: .neck
        case .top: .top
        case .bottom: .bottom
        case .fullBody: .fullBody
        case .feet: .feet
        case .heldLeft, .heldRight: .held
        case .back: .back
        }
    }

    /// Slots that can never be filled at the same time as this one.
    var exclusiveWith: [Slot] {
        switch self {
        case .fullBody: [.top, .bottom]
        case .top, .bottom: [.fullBody]
        default: []
        }
    }

    /// The wardrobe tab that shows items for this slot.
    var category: WardrobeCategory {
        switch self {
        case .head: .hats
        case .face: .glasses
        case .neck: .neck
        case .top: .tops
        case .bottom: .bottoms
        case .fullBody: .dresses
        case .feet: .shoes
        case .heldLeft, .heldRight: .hold
        case .back: .back
        }
    }

    /// Region of the 1000×1500 artboard shown on a wardrobe tile when the item gives none.
    var defaultThumbnailCrop: CGRect {
        switch self {
        case .head: CGRect(x: 250, y: 60, width: 500, height: 500)
        case .face: CGRect(x: 250, y: 215, width: 500, height: 500)
        case .neck: CGRect(x: 280, y: 580, width: 440, height: 440)
        case .top: CGRect(x: 180, y: 590, width: 640, height: 640)
        case .bottom: CGRect(x: 220, y: 930, width: 560, height: 560)
        case .fullBody: CGRect(x: 150, y: 620, width: 700, height: 700)
        case .feet: CGRect(x: 240, y: 1160, width: 520, height: 520)
        case .heldLeft: CGRect(x: 40, y: 900, width: 350, height: 350)
        case .heldRight: CGRect(x: 610, y: 900, width: 350, height: 350)
        case .back: CGRect(x: 150, y: 580, width: 700, height: 700)
        }
    }
}

/// A z-order layer of the plush composite, back to front. See docs/SPEC.md §4.4.
nonisolated enum Band: String, Codable, CaseIterable, Hashable, Sendable, Comparable {
    case back, animalBack, animalBody, feet, bottom, top, fullBody, neck
    case animalHead, face, head, animalFront, held

    var zOrder: Int {
        switch self {
        case .back: 10
        case .animalBack: 20
        case .animalBody: 30
        case .feet: 40
        case .bottom: 50
        case .top: 60
        case .fullBody: 70
        case .neck: 80
        case .animalHead: 90
        case .face: 100
        case .head: 110
        case .animalFront: 120
        case .held: 130
        }
    }

    /// True for bands that hold the animal's own art rather than something it wears.
    var isAnimal: Bool {
        switch self {
        case .animalBack, .animalBody, .animalHead, .animalFront: true
        default: false
        }
    }

    static func < (lhs: Band, rhs: Band) -> Bool { lhs.zOrder < rhs.zOrder }
}

/// The tabs of the wardrobe, in display order. See docs/SPEC.md §2.2 (S5).
nonisolated enum WardrobeCategory: String, CaseIterable, Hashable, Sendable {
    case outfits, tops, bottoms, dresses, shoes, hats, glasses, neck, hold, back, places

    /// Slots whose items appear in this tab. Empty for `outfits` and `places`.
    var slots: [Slot] {
        switch self {
        case .outfits, .places: []
        case .tops: [.top]
        case .bottoms: [.bottom]
        case .dresses: [.fullBody]
        case .shoes: [.feet]
        case .hats: [.head]
        case .glasses: [.face]
        case .neck: [.neck]
        case .hold: [.heldLeft, .heldRight]
        case .back: [.back]
        }
    }
}

/// How firmly a friend was stuffed. Changes how much it squishes when tapped.
nonisolated enum FluffLevel: String, Codable, CaseIterable, Sendable {
    case soft, cuddly, firm

    /// Pump progress (0–1) at which each zone of the Fluff Station begins.
    static let softThreshold = 1.0 / 3.0
    static let cuddlyThreshold = 2.0 / 3.0
    static let firmThreshold = 0.92

    /// The zone the pump meter is in, or nil while there is too little fluff to continue.
    static func level(forProgress progress: Double) -> FluffLevel? {
        switch progress {
        case ..<softThreshold: nil
        case ..<cuddlyThreshold: .soft
        case ..<firmThreshold: .cuddly
        default: .firm
        }
    }

    /// Multiplier on the tap-squish animation. See docs/SPEC.md §4.7.
    var squishAmplitude: Double {
        switch self {
        case .soft: 1.3
        case .cuddly: 1.0
        case .firm: 0.7
        }
    }
}

/// Size of the artboard every plush layer is drawn on. See docs/SPEC.md §4.3.
nonisolated enum Artboard {
    static let width: CGFloat = 1000
    static let height: CGFloat = 1500
    static let aspectRatio: CGFloat = width / height
    /// The y coordinate the feet stand on.
    static let groundLine: CGFloat = 1420
}
