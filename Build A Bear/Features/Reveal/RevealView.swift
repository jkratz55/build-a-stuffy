import SwiftUI

/// S7 — Ta-da! The finished friend with confetti, its friendship card, and the buttons to
/// put it on the shelf or take a picture. See docs/SPEC.md §2.2.
struct RevealView: View {
    let friend: SavedFriend

    @Environment(AppRouter.self) private var router
    @Environment(FriendStore.self) private var store
    @Environment(\.catalog) private var catalog
    @Environment(SoundPlayer.self) private var sound: SoundPlayer?
    @State private var attention = 0
    @State private var showsCard = false

    var body: some View {
        AdaptiveSplit(primaryFraction: 0.56) { _ in
            ZStack(alignment: .topLeading) {
                PlushieStage(design: friend.design(in: catalog), nameTag: friend.name, attention: attention, isPlayful: true) {
                    sound?.play(.giggle)
                }
                Confetti()
                BackButton()
                    .padding(16)
            }
        } secondary: { _ in
            VStack(spacing: 18) {
                Spacer(minLength: 0)
                if showsCard {
                    FriendshipCard(name: friend.name, design: friend.design(in: catalog), madeOn: .now)
                        .transition(.move(edge: .bottom).combined(with: .opacity))
                }
                BigButton(title: "Put on My Shelf", systemImage: "heart.fill", action: save)
                    .accessibilityIdentifier("reveal.save")
                TakePictureButton(friend: friend)
                    .accessibilityIdentifier("reveal.picture")
                Spacer(minLength: 0)
            }
            .padding(20)
            .frame(maxWidth: .infinity, maxHeight: .infinity)
            .background(Theme.cream)
        }
        .background(Theme.cream.ignoresSafeArea())
        .onAppear {
            attention += 1
            sound?.play(.tada)
            withAnimation(.spring(response: 0.5, dampingFraction: 0.75).delay(0.35)) {
                showsCard = true
            }
        }
    }

    private func save() {
        store.finish(friend)
        store.refreshThumbnail(for: friend, catalog: catalog)
        store.flush()
        router.highlightedFriendID = friend.id
        // Leave the creation flow behind: Back from the shelf goes Home.
        router.replaceAll(with: [.shelf])
    }
}

/// The keepsake shown when a friend is finished: its name, what it is, the day it was made,
/// its wish and how fluffy it is.
struct FriendshipCard: View {
    let name: String
    let design: PlushieDesign
    let madeOn: Date

    @Environment(\.catalog) private var catalog

    var body: some View {
        let animal = catalog.animal(design.animalID)
        let charm = design.charmID.flatMap(catalog.charm)

        VStack(spacing: 12) {
            Text("Friendship Card")
                .font(Theme.font(16))
                .textCase(.uppercase)
                .kerning(1.5)
                .foregroundStyle(Theme.berry)
            Text(name)
                .font(Theme.font(34))
                .foregroundStyle(Theme.cocoa)
                .lineLimit(1)
                .minimumScaleFactor(0.5)

            Grid(alignment: .leading, horizontalSpacing: 18, verticalSpacing: 12) {
                GridRow {
                    fact("I am a", value: Text(animal?.name ?? "Friend")) {
                        if let animal {
                            AnimalThumbnail(animal: animal, width: 30)
                        }
                    }
                    fact("Made on", value: Text(madeOn, format: .dateTime.day().month(.abbreviated).year())) {
                        Image(systemName: "calendar")
                    }
                }
                GridRow {
                    fact("My wish", value: Text(charm?.name ?? String(localized: "A secret"))) {
                        if let charm {
                            Image(charm.asset).resizable().scaledToFit()
                        } else {
                            Image(systemName: "sparkles")
                        }
                    }
                    fact("I feel", value: Text(design.fluff.title)) {
                        Image(systemName: design.fluff.systemImage)
                    }
                }
            }
        }
        .padding(.horizontal, 22)
        .padding(.vertical, 18)
        .frame(maxWidth: 440)
        .background(.white, in: .rect(cornerRadius: 30))
        .overlay(
            RoundedRectangle(cornerRadius: 30)
                .strokeBorder(Theme.bubblegum, style: StrokeStyle(lineWidth: 5, dash: [14, 9]))
        )
        .shadow(color: Theme.cocoa.opacity(0.18), radius: 6, y: 4)
        .accessibilityElement(children: .combine)
        .accessibilityIdentifier("reveal.card")
    }

    private func fact<Icon: View>(
        _ caption: LocalizedStringKey,
        value: Text,
        @ViewBuilder icon: () -> Icon
    ) -> some View {
        HStack(spacing: 10) {
            icon()
                .font(.system(size: 22, weight: .heavy))
                .foregroundStyle(Theme.cocoa)
                .frame(width: 44, height: 46)
                .background(Theme.peach, in: .rect(cornerRadius: 12))
            VStack(alignment: .leading, spacing: 1) {
                Text(caption)
                    .font(Theme.font(13, weight: .semibold))
                    .foregroundStyle(Theme.cocoa.opacity(0.65))
                value
                    .font(Theme.font(18))
                    .foregroundStyle(Theme.cocoa)
                    .lineLimit(1)
                    .minimumScaleFactor(0.6)
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }
}

#Preview {
    let store = FriendStore(inMemory: true)
    let friend = store.createDraft(animalID: CatalogLoader.loadBundled().animals.first?.id ?? "")
    RevealView(friend: friend)
        .previewEnvironment(store: store)
        .onAppear { store.rename(friend, to: "Biscuit") }
}
