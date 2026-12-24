import AVFoundation
import Observation
import os

/// The game's sound effects (docs/SPEC.md §4.8). Each is a short generated WAV in the
/// bundle named `sfx-<cue>.wav`; see Tools/audio/make_sounds.py.
enum SoundCue: String, CaseIterable {
    case tap, equip, unequip, pop, fluff, sparkle, tada, giggle, shutter

    var fileName: String { "sfx-\(rawValue)" }
}

/// Plays sound effects. A missing or unreadable sound is skipped silently — sound must
/// never be able to break the game.
@Observable
final class SoundPlayer {
    @ObservationIgnored private let settings: AppSettings
    /// A few players per cue so the same sound can overlap itself on rapid taps.
    @ObservationIgnored private var players: [SoundCue: [AVAudioPlayer]] = [:]
    @ObservationIgnored private var nextPlayer: [SoundCue: Int] = [:]
    @ObservationIgnored private let logger = Logger(subsystem: "StuffieStudio", category: "Sound")

    private static let voicesPerCue = 3

    init(settings: AppSettings, bundle: Bundle = .main) {
        self.settings = settings
        // Ambient: mixes with other audio and follows the device's mute setting.
        try? AVAudioSession.sharedInstance().setCategory(.ambient, options: .mixWithOthers)
        for cue in SoundCue.allCases {
            guard let url = bundle.url(forResource: cue.fileName, withExtension: "wav") else {
                logger.info("No sound file for \(cue.rawValue, privacy: .public)")
                continue
            }
            let voices = cue == .fluff ? 1 : Self.voicesPerCue
            players[cue] = (0..<voices).compactMap { _ in
                let player = try? AVAudioPlayer(contentsOf: url)
                player?.prepareToPlay()
                return player
            }
        }
    }

    /// True when the cue's sound file was found and loaded.
    func isAvailable(_ cue: SoundCue) -> Bool {
        !(players[cue] ?? []).isEmpty
    }

    func play(_ cue: SoundCue) {
        guard settings.soundEnabled, let voices = players[cue], !voices.isEmpty else { return }
        let index = (nextPlayer[cue] ?? 0) % voices.count
        nextPlayer[cue] = index + 1
        let player = voices[index]
        player.numberOfLoops = 0
        player.currentTime = 0
        player.play()
    }

    /// Plays a cue over and over until `stopLoop` is called (the fluff pump).
    func startLoop(_ cue: SoundCue) {
        guard settings.soundEnabled, let player = players[cue]?.first, !player.isPlaying else { return }
        player.numberOfLoops = -1
        player.currentTime = 0
        player.play()
    }

    func stopLoop(_ cue: SoundCue) {
        players[cue]?.first?.stop()
    }
}
