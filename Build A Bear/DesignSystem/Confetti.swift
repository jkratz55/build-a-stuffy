import SwiftUI

/// A burst of falling paper confetti (docs/SPEC.md §4.7): about 120 pieces over 2.5 s.
/// Draws nothing when Reduce Motion is on.
struct Confetti: View {
    var pieceCount = 120
    var duration: Double = 2.5

    @Environment(\.motionReduced) private var reduceMotion
    @State private var start = Date.now
    @State private var pieces: [Piece] = []
    @State private var isRunning = false

    private struct Piece {
        let x: Double          // start position, 0–1 across the width
        let delay: Double      // seconds before it appears
        let speed: Double      // fraction of the height per second
        let drift: Double      // sideways sway, in points
        let size: Double
        let spin: Double       // turns per second
        let color: Color
    }

    var body: some View {
        if !reduceMotion {
            TimelineView(.animation(paused: !isRunning)) { timeline in
                Canvas { context, size in
                    let elapsed = timeline.date.timeIntervalSince(start)
                    guard elapsed < duration + 1 else { return }
                    for piece in pieces {
                        let t = elapsed - piece.delay
                        guard t > 0 else { continue }
                        let y = -20 + t * piece.speed * size.height
                        guard y < size.height + 20 else { continue }
                        let x = piece.x * size.width + sin(t * 3 + piece.x * 10) * piece.drift
                        let fade = min(1, max(0, (duration + 0.6 - elapsed) / 0.6))
                        var layer = context
                        layer.opacity = fade
                        layer.translateBy(x: x, y: y)
                        layer.rotate(by: .degrees(t * piece.spin * 360))
                        let rect = CGRect(x: -piece.size / 2, y: -piece.size / 4, width: piece.size, height: piece.size / 2)
                        layer.fill(Path(roundedRect: rect, cornerRadius: 2), with: .color(piece.color))
                    }
                }
            }
            .allowsHitTesting(false)
            .accessibilityHidden(true)
            .task {
                start = .now
                pieces = Self.makePieces(count: pieceCount, duration: duration)
                isRunning = true
                // Stop redrawing once every piece has fallen and faded.
                try? await Task.sleep(for: .seconds(duration + 1.2))
                isRunning = false
            }
        }
    }

    private static func makePieces(count: Int, duration: Double) -> [Piece] {
        let colors = [Theme.bubblegum, Theme.sunshine, Theme.mint, Theme.sky, Theme.lavender, Theme.berry]
        return (0..<count).map { index in
            Piece(
                x: .random(in: 0...1),
                delay: .random(in: 0...(duration * 0.35)),
                speed: .random(in: 0.45...0.9),
                drift: .random(in: 8...28),
                size: .random(in: 12...22),
                spin: .random(in: 0.3...1.2) * (Bool.random() ? 1 : -1),
                color: colors[index % colors.count]
            )
        }
    }
}

#Preview {
    Confetti()
        .background(Theme.cream)
}
