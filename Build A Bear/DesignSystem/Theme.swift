import SwiftUI

/// Design tokens from docs/SPEC.md §4.6 and §5.1.
/// Colours live in the asset catalog under the `Colors` namespace so they never collide
/// with SwiftUI's built-in names (`.mint`, etc.).
enum Theme {
    static let cream = Color("Colors/cream")
    static let peach = Color("Colors/peach")
    static let bubblegum = Color("Colors/bubblegum")
    static let berry = Color("Colors/berry")
    static let sky = Color("Colors/sky")
    static let mint = Color("Colors/mint")
    static let lavender = Color("Colors/lavender")
    static let sunshine = Color("Colors/sunshine")
    static let cocoa = Color("Colors/cocoa")
    static let woodLight = Color("Colors/woodLight")
    static let woodDark = Color("Colors/woodDark")

    /// Rounded, heavy type in the size given. All UI text uses this.
    static func font(_ size: CGFloat, weight: Font.Weight = .heavy) -> Font {
        .system(size: size, weight: weight, design: .rounded)
    }

    enum Metrics {
        /// Minimum size of anything a child can tap.
        static let minTarget: CGFloat = 64
        /// Minimum height of primary buttons.
        static let primaryHeight: CGFloat = 88
        /// Minimum side of a wardrobe tile.
        static let tile: CGFloat = 110
        static let cornerRadius: CGFloat = 28
    }
}
