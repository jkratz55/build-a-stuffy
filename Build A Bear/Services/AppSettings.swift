import Foundation
import Observation

/// The parent's choices, kept in `UserDefaults`. See docs/SPEC.md §2.2 (S10).
@Observable
final class AppSettings {
    private enum Key {
        static let soundEnabled = "soundEnabled"
    }

    @ObservationIgnored private let defaults: UserDefaults

    /// Whether sound effects play. On by default.
    var soundEnabled: Bool {
        didSet { defaults.set(soundEnabled, forKey: Key.soundEnabled) }
    }

    init(defaults: UserDefaults = .standard) {
        self.defaults = defaults
        soundEnabled = defaults.object(forKey: Key.soundEnabled) as? Bool ?? true
    }
}
