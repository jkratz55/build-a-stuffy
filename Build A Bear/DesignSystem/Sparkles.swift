import SwiftUI

/// A short burst of sparkles, thrown each time `trigger` changes. Used when a friend puts
/// something on (docs/SPEC.md §4.7). Draws nothing when Reduce Motion is on.
struct SparkleBurst: View {
    let trigger: Int
    var count = 8
    var duration: Double = 0.7

    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @State private var start: Date?
    @State private var sparkles: [Sparkle] = []

    private struct Sparkle {
        let angle: Double      // direction it flies, radians
        let distance: Double   // how far, as a fraction of the smaller side
        let size: Double
        let delay: Double
        let color: Color
    }

    var body: some View {
        TimelineView(.animation(paused: start == nil)) { timeline in
            Canvas { context, size in
                guard let start else { return }
                let elapsed = timeline.date.timeIntervalSince(start)
                let reach = min(size.width, size.height)
                for sparkle in sparkles {
                    let t = (elapsed - sparkle.delay) / (duration - sparkle.delay)
                    guard t > 0, t < 1 else { continue }
                    let eased = 1 - pow(1 - t, 3)
                    let radius = (0.18 + sparkle.distance * eased) * reach
                    let centre = CGPoint(
                        x: size.width / 2 + cos(sparkle.angle) * radius,
                        y: size.height / 2 + sin(sparkle.angle) * radius
                    )
                    let scale = sin(.pi * t) * sparkle.size
                    context.fill(Self.star(at: centre, radius: scale), with: .color(sparkle.color))
                }
            }
        }
        .allowsHitTesting(false)
        .accessibilityHidden(true)
        .onChange(of: trigger) {
            guard !reduceMotion else { return }
            sparkles = Self.makeSparkles(count: count)
            let began = Date.now
            start = began
            Task {
                try? await Task.sleep(for: .seconds(duration + 0.1))
                // Stop the timeline unless a newer burst has started since.
                if start == began { start = nil }
            }
        }
    }

    private static func makeSparkles(count: Int) -> [Sparkle] {
        let colors = [Theme.sunshine, .white, Theme.bubblegum, Theme.sky]
        return (0..<count).map { index in
            Sparkle(
                angle: (Double(index) + .random(in: -0.3...0.3)) / Double(count) * 2 * .pi,
                distance: .random(in: 0.2...0.32),
                size: .random(in: 12...24),
                delay: .random(in: 0...0.12),
                color: colors[index % colors.count]
            )
        }
    }

    /// A four-pointed sparkle.
    private static func star(at centre: CGPoint, radius: Double) -> Path {
        var path = Path()
        let inner = radius * 0.32
        for index in 0..<8 {
            let angle = Double(index) * .pi / 4 - .pi / 2
            let r = index.isMultiple(of: 2) ? radius : inner
            let point = CGPoint(x: centre.x + cos(angle) * r, y: centre.y + sin(angle) * r)
            if index == 0 { path.move(to: point) } else { path.addLine(to: point) }
        }
        path.closeSubpath()
        return path
    }
}

/// Puffs of fluff streaming from a point at the bottom toward the middle, for as long as
/// `isActive` is true. Used in the Fluff Station. Draws nothing when Reduce Motion is on.
struct FluffPuffs: View {
    let isActive: Bool
    var count = 9

    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    var body: some View {
        TimelineView(.animation(paused: !isActive)) { timeline in
            Canvas { context, size in
                guard isActive, !reduceMotion else { return }
                let time = timeline.date.timeIntervalSinceReferenceDate
                let source = CGPoint(x: size.width / 2, y: size.height)
                let target = CGPoint(x: size.width / 2, y: size.height * 0.5)
                for index in 0..<count {
                    // Each puff loops along the path, offset so they form a steady stream.
                    let phase = (time * 1.4 + Double(index) / Double(count)).truncatingRemainder(dividingBy: 1)
                    let sway = sin(phase * .pi) * (index.isMultiple(of: 2) ? 1 : -1) * size.width * 0.12
                    let centre = CGPoint(
                        x: source.x + (target.x - source.x) * phase + sway,
                        y: source.y + (target.y - source.y) * phase
                    )
                    let radius = (14 + Double(index % 3) * 6) * (0.6 + 0.4 * sin(phase * .pi))
                    var puff = context
                    puff.opacity = min(1, (1 - phase) * 2.5) * 0.95
                    puff.fill(Path(ellipseIn: CGRect(x: centre.x - radius, y: centre.y - radius,
                                                     width: radius * 2, height: radius * 2)),
                              with: .color(.white))
                }
            }
        }
        .allowsHitTesting(false)
        .accessibilityHidden(true)
    }
}

#Preview {
    @Previewable @State var trigger = 0
    VStack {
        SparkleBurst(trigger: trigger)
            .frame(width: 300, height: 300)
            .background(Theme.lavender)
        Button("Sparkle") { trigger += 1 }
        FluffPuffs(isActive: true)
            .frame(width: 300, height: 300)
            .background(Theme.sky)
    }
}
