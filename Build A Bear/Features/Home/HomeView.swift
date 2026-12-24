import SwiftUI
import SwiftData

/// S1 — the shop front: make a new friend, visit the shelf, or carry on with an unfinished
/// friend. See docs/SPEC.md §2.2.
struct HomeView: View {
    @Environment(AppRouter.self) private var router
    @Environment(\.catalog) private var catalog

    @Query(filter: #Predicate<SavedFriend> { !$0.isDraft }, sort: \SavedFriend.createdAt, order: .reverse)
    private var friends: [SavedFriend]
    @Query(filter: #Predicate<SavedFriend> { $0.isDraft }, sort: \SavedFriend.updatedAt, order: .reverse)
    private var drafts: [SavedFriend]

    #if DEBUG
    @State private var debugScreen = DebugScreen.requestedAtLaunch
    #endif

    var body: some View {
        ZStack {
            VStack(spacing: 24) {
                Text("Stuffie Studio")
                    .themeFont(64)
                    .foregroundStyle(Theme.cocoa)
                    .lineLimit(1)
                    .minimumScaleFactor(0.5)
                    .padding(.horizontal, 40)
                    .padding(.vertical, 14)
                    .background(Theme.cream, in: .rect(cornerRadius: 36))
                    .overlay(RoundedRectangle(cornerRadius: 36).strokeBorder(Theme.woodDark, lineWidth: 6))
                    .shadow(color: Theme.cocoa.opacity(0.2), radius: 6, y: 4)

                Spacer(minLength: 0)

                // Side by side when there is room, stacked when there is not.
                ViewThatFits {
                    HStack(spacing: 16) { cards }
                    VStack(spacing: 18) { cards }
                }

                Spacer(minLength: 0)
            }
            .padding(32)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
        // As a background the oversized fill image cannot stretch the layout.
        .background { backdrop }
        .overlay(alignment: .topTrailing) {
            ParentGateButton { router.show(.settings) }
                .padding(16)
        }
        #if DEBUG
        .overlay(alignment: .bottomTrailing) {
            RoundIconButton(systemImage: "square.grid.3x3.fill", label: "Contact sheet", tint: Theme.lavender, size: 56) {
                debugScreen = .contactSheet
            }
            .padding(20)
        }
        .fullScreenCover(item: $debugScreen) { screen in
            switch screen {
            case .contactSheet: ContactSheetView()
            case .svgSpike: SVGSpikeView()
            }
        }
        #endif
    }

    private var backdrop: some View {
        ZStack {
            Theme.cream
            if let asset = catalog.place(PlushieDesign.defaultPlaceID)?.asset {
                Image(asset)
                    .resizable()
                    .scaledToFill()
                    .accessibilityHidden(true)
            }
        }
        .ignoresSafeArea()
    }

    @ViewBuilder private var cards: some View {
        HomeCard(title: "Make a Friend", tint: Theme.bubblegum) {
            if let animal = catalog.animals.first {
                AnimalThumbnail(animal: animal, width: 118)
                    .overlay(alignment: .bottomTrailing) { badge(systemImage: "plus", tint: Theme.sunshine) }
            }
        } action: {
            router.show(.chooser)
        }
        .accessibilityIdentifier("home.make")

        if let draft = drafts.first {
            HomeCard(title: "Keep Going", tint: Theme.sunshine) {
                PlushieView(design: draft.design(in: catalog))
                    .frame(width: 118)
                    .overlay(alignment: .bottomTrailing) { badge(systemImage: "arrow.right", tint: Theme.mint) }
            } action: {
                router.show(.dressing(draft.id))
            }
            .accessibilityIdentifier("home.keepGoing")
        }

        HomeCard(title: "My Friends", tint: Theme.sky) {
            ZStack {
                if let newest = friends.first {
                    FriendThumbnail(friend: newest)
                        .frame(width: 132, height: 176)
                        .clipShape(.rect(cornerRadius: 20))
                        .overlay(RoundedRectangle(cornerRadius: 20).strokeBorder(.white, lineWidth: 4))
                } else {
                    Image(systemName: "teddybear.fill")
                        .font(.system(size: 96))
                        .foregroundStyle(Theme.cocoa.opacity(0.75))
                }
            }
            .overlay(alignment: .bottomTrailing) {
                // A capsule, so a big count or big text never gets clipped.
                Text("\(friends.count)")
                    .themeFont(26)
                    .foregroundStyle(Theme.cocoa)
                    .padding(.horizontal, 12)
                    .frame(minWidth: 48, minHeight: 48)
                    .background(Theme.cream, in: .capsule)
                    .overlay(Capsule().strokeBorder(.white, lineWidth: 4))
                    .fixedSize()
                    .offset(x: 16, y: 10)
                    .accessibilityHidden(true)
            }
        } action: {
            router.show(.shelf)
        }
        .accessibilityIdentifier("home.friends")
        .accessibilityValue(Text("\(friends.count) friends"))
    }

    private func badge(systemImage: String, tint: Color) -> some View {
        Image(systemName: systemImage)
            .font(.system(size: 26, weight: .heavy))
            .foregroundStyle(Theme.cocoa)
            .frame(width: 52, height: 52)
            .background(tint, in: .circle)
            .overlay(Circle().strokeBorder(.white, lineWidth: 4))
            .offset(x: 18, y: 6)
            .accessibilityHidden(true)
    }
}

/// One of the very large picture buttons on Home.
private struct HomeCard<Picture: View>: View {
    let title: LocalizedStringKey
    let tint: Color
    @ViewBuilder let picture: () -> Picture
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            VStack(spacing: 10) {
                picture()
                    .frame(height: 180)
                Text(title)
                    .themeFont(30)
                    .foregroundStyle(Theme.cocoa)
                    .lineLimit(1)
                    .minimumScaleFactor(0.6)
            }
            .padding(18)
            .frame(width: 236, height: 270)
            .background(tint, in: .rect(cornerRadius: 44))
            .overlay(RoundedRectangle(cornerRadius: 44).strokeBorder(.white, lineWidth: 6))
            .shadow(color: Theme.cocoa.opacity(0.25), radius: 8, y: 5)
        }
        .buttonStyle(SquishButtonStyle())
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(Text(title))
        .accessibilityAddTraits(.isButton)
    }
}

/// A friend's saved shelf picture, or a live drawing if it has none yet.
struct FriendThumbnail: View {
    let friend: SavedFriend
    @Environment(\.catalog) private var catalog

    var body: some View {
        if let data = friend.thumbnailPNG,
           let image = ThumbnailCache.shared.decoded(
               key: "\(friend.id.uuidString)-\(friend.updatedAt.timeIntervalSinceReferenceDate)", data: data) {
            Image(uiImage: image)
                .resizable()
                .scaledToFill()
        } else {
            FriendPortrait(design: friend.design(in: catalog))
        }
    }
}

#Preview {
    HomeView()
        .previewEnvironment()
}
