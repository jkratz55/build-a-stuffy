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

    /// The largest text size the layouts are designed for (docs/SPEC.md §5.3). The root
    /// view caps Dynamic Type here so nothing clips.
    static let largestTextSize = DynamicTypeSize.xxxLarge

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

extension View {
    /// Rounded, heavy type at `size` points that grows with the reader's text-size setting.
    /// All UI text uses this.
    func themeFont(_ size: CGFloat, weight: Font.Weight = .heavy) -> some View {
        modifier(ThemeFont(size: size, weight: weight))
    }
}

private struct ThemeFont: ViewModifier {
    @ScaledMetric private var size: CGFloat
    private let weight: Font.Weight

    init(size: CGFloat, weight: Font.Weight) {
        _size = ScaledMetric(wrappedValue: size, relativeTo: .body)
        self.weight = weight
    }

    func body(content: Content) -> some View {
        content.font(.system(size: size, weight: weight, design: .rounded))
    }
}

extension EnvironmentValues {
    /// True when movement should be kept to a minimum: the system Reduce Motion setting is
    /// on, or the app is being driven by a UI test. Views read this instead of the system
    /// value so there is one switch for both.
    @Entry var motionReduced: Bool = false
    /// True while a UI test is driving the app.
    @Entry var isUITesting: Bool = false
}
