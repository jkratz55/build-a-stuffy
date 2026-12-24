import Photos
import SwiftUI
import UIKit

/// Saves a picture of a friend to the photo library (docs/SPEC.md §6.8). Uses add-only
/// access, so the app can never read the family's photos.
enum PhotoExporter {
    enum Outcome: Equatable {
        case saved
        /// The parent has not allowed adding photos.
        case denied
        case failed
    }

    /// Size of the saved picture in pixels.
    static let pixelSize = CGSize(width: 2048, height: 1536)

    /// Draws the friend on its stage with its name tag. Returns nil if drawing fails.
    static func render(design: PlushieDesign, name: String, catalog: Catalog) -> UIImage? {
        let scale: CGFloat = 2
        let renderer = ImageRenderer(
            content: PlushieStage(design: design, nameTag: name)
                .frame(width: pixelSize.width / scale, height: pixelSize.height / scale)
                .environment(\.catalog, catalog)
        )
        renderer.scale = scale
        return renderer.uiImage
    }

    /// Renders the picture and adds it to the photo library, asking for permission the first time.
    static func save(design: PlushieDesign, name: String, catalog: Catalog) async -> Outcome {
        guard let data = render(design: design, name: name, catalog: catalog)?.pngData() else {
            return .failed
        }
        let status = await PHPhotoLibrary.requestAuthorization(for: .addOnly)
        guard status == .authorized || status == .limited else {
            return .denied
        }
        do {
            try await PHPhotoLibrary.shared().performChanges {
                PHAssetCreationRequest.forAsset().addResource(with: .photo, data: data, options: nil)
            }
            return .saved
        } catch {
            return .failed
        }
    }
}

/// The "Take a Picture" button, with its own picture-based feedback: a tick when the photo
/// is saved, or a gentle hint for a grown-up when photos are not allowed.
struct TakePictureButton: View {
    let friend: SavedFriend
    var isCompact = false

    @Environment(\.catalog) private var catalog
    @Environment(SoundPlayer.self) private var sound: SoundPlayer?
    @State private var outcome: PhotoExporter.Outcome?
    @State private var isSaving = false

    var body: some View {
        Group {
            if isCompact {
                // The round button has no room for words, so its feedback floats above it.
                RoundIconButton(systemImage: "camera.fill", label: "Take a Picture", tint: Theme.lavender, action: takePicture)
                    .overlay(alignment: .top) {
                        if let outcome {
                            feedback(for: outcome)
                                .fixedSize()
                                .offset(y: -64)
                                .transition(.scale(scale: 0.6, anchor: .bottom).combined(with: .opacity))
                        }
                    }
            } else if let outcome {
                // The wide button shows its own result for a moment.
                BigButton(
                    title: Self.message(for: outcome),
                    systemImage: outcome == .saved ? "checkmark.circle.fill" : "exclamationmark.triangle.fill",
                    tint: outcome == .saved ? Theme.mint : Theme.sunshine,
                    action: {}
                )
                .allowsHitTesting(false)
            } else {
                BigButton(title: "Take a Picture", systemImage: "camera.fill", tint: Theme.lavender, action: takePicture)
            }
        }
        .disabled(isSaving)
        .animation(.spring(response: 0.3, dampingFraction: 0.7), value: outcome)
    }

    private static func message(for outcome: PhotoExporter.Outcome) -> LocalizedStringKey {
        switch outcome {
        case .saved: "Saved to Photos!"
        case .denied: "Ask a grown-up to allow Photos"
        case .failed: "That didn't work"
        }
    }

    private func feedback(for outcome: PhotoExporter.Outcome) -> some View {
        let saved = outcome == .saved
        return HStack(spacing: 8) {
            Image(systemName: saved ? "checkmark.circle.fill" : "exclamationmark.triangle.fill")
                .font(.system(size: 24, weight: .heavy))
            Text(Self.message(for: outcome))
                .font(Theme.font(18))
        }
        .foregroundStyle(Theme.cocoa)
        .padding(.horizontal, 16)
        .padding(.vertical, 10)
        .background(saved ? Theme.mint : Theme.sunshine, in: .capsule)
        .overlay(Capsule().strokeBorder(.white, lineWidth: 4))
        .shadow(color: Theme.cocoa.opacity(0.2), radius: 4, y: 2)
    }

    private func takePicture() {
        guard !isSaving else { return }
        isSaving = true
        sound?.play(.shutter)
        let design = friend.design(in: catalog)
        let name = friend.name
        Task {
            let result = await PhotoExporter.save(design: design, name: name, catalog: catalog)
            outcome = result
            isSaving = false
            try? await Task.sleep(for: .seconds(3))
            if outcome == result { outcome = nil }
        }
    }
}
