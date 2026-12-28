import 'dart:convert';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_tts/flutter_tts.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';
import 'package:share_plus/share_plus.dart';

import 'api.dart';
import 'store.dart';
import 'theme.dart';

void main() {
  runApp(const ProviderScope(child: WorldWisdomApp()));
}

final apiProvider = Provider((ref) => WisdomApi());
final storeProvider = Provider((ref) => LocalStore());

class WorldWisdomApp extends ConsumerWidget {
  const WorldWisdomApp({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final router = GoRouter(
      routes: [
        GoRoute(path: '/', builder: (_, _) => const OnboardingScreen()),
        GoRoute(path: '/home', builder: (_, _) => const HomeShell()),
        GoRoute(path: '/study/:id', builder: (_, state) => StudyScreen(id: state.pathParameters['id']!)),
      ],
    );
    return MaterialApp.router(
      title: 'World Wisdom',
      theme: buildTheme(dark: false),
      darkTheme: buildTheme(dark: true),
      routerConfig: router,
    );
  }
}

class OnboardingScreen extends ConsumerStatefulWidget {
  const OnboardingScreen({super.key});
  @override
  ConsumerState<OnboardingScreen> createState() => _OnboardingScreenState();
}

class _OnboardingScreenState extends ConsumerState<OnboardingScreen> {
  String lang = 'en';
  int step = 0;
  final interests = <String>{};

  @override
  void initState() {
    super.initState();
    _resume();
  }

  Future<void> _resume() async {
    final done = await ref.read(storeProvider).getPref('onboarding');
    if (done == '1' && mounted) context.go('/home');
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Stack(
        fit: StackFit.expand,
        children: [
          Image.asset('assets/images/bg-library-hall.jpg', fit: BoxFit.cover),
          Container(color: const Color(0xB8102820)),
          SafeArea(
            child: Padding(
              padding: const EdgeInsets.all(24),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Spacer(),
                  const Text('WORLD WISDOM', style: TextStyle(color: WwColors.gold, letterSpacing: 2)),
                  const SizedBox(height: 8),
                  const Text('Ancient Wisdom. Modern Life.', style: TextStyle(color: WwColors.ivory, fontFamily: 'NotoSerif', fontSize: 34)),
                  const SizedBox(height: 24),
                  if (step == 0) ...[
                    const Text('Choose your language', style: TextStyle(color: WwColors.ivory, fontSize: 18)),
                    const SizedBox(height: 12),
                    for (final item in [('en', 'English'), ('ta', 'தமிழ்'), ('hi', 'हिन्दी')])
                      ListTile(
                        title: Text(item.$2, style: const TextStyle(color: WwColors.ivory)),
                        selected: lang == item.$1,
                        onTap: () => setState(() => lang = item.$1),
                      ),
                    FilledButton(onPressed: () => setState(() => step = 1), child: const Text('Continue')),
                  ] else ...[
                    const Text('What is on your mind?', style: TextStyle(color: WwColors.ivory, fontSize: 18)),
                    Wrap(
                      spacing: 8,
                      children: ['Calm', 'Work', 'Love', 'Courage', 'Learning', 'Purpose']
                          .map((item) => FilterChip(
                                label: Text(item),
                                selected: interests.contains(item),
                                onSelected: (value) => setState(() => value ? interests.add(item) : interests.remove(item)),
                              ))
                          .toList(),
                    ),
                    const SizedBox(height: 16),
                    FilledButton(
                      onPressed: () async {
                        final store = ref.read(storeProvider);
                        await store.setPref('onboarding', '1');
                        await store.setPref('lang', lang);
                        if (context.mounted) context.go('/home');
                      },
                      child: const Text('Begin reading'),
                    ),
                  ],
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class HomeShell extends ConsumerStatefulWidget {
  const HomeShell({super.key});
  @override
  ConsumerState<HomeShell> createState() => _HomeShellState();
}

class _HomeShellState extends ConsumerState<HomeShell> {
  int index = 0;

  @override
  Widget build(BuildContext context) {
    final pages = [
      const FeedScreen(),
      const DiscoverScreen(),
      const PlaceholderScreen(title: 'Game of Life', body: 'Interactive scenarios arrive in a later release. The wisdom library is open now.'),
      const LibraryScreen(),
      const JourneyScreen(),
    ];
    return Scaffold(
      body: pages[index],
      bottomNavigationBar: NavigationBar(
        selectedIndex: index,
        onDestinationSelected: (value) => setState(() => index = value),
        destinations: const [
          NavigationDestination(icon: Icon(Icons.auto_stories_outlined), label: 'Feed'),
          NavigationDestination(icon: Icon(Icons.explore_outlined), label: 'Discover'),
          NavigationDestination(icon: Icon(Icons.spa_outlined), label: 'Life'),
          NavigationDestination(icon: Icon(Icons.local_library_outlined), label: 'Library'),
          NavigationDestination(icon: Icon(Icons.park_outlined), label: 'Journey'),
        ],
      ),
    );
  }
}

class FeedScreen extends ConsumerStatefulWidget {
  const FeedScreen({super.key});
  @override
  ConsumerState<FeedScreen> createState() => _FeedScreenState();
}

class _FeedScreenState extends ConsumerState<FeedScreen> {
  final cards = <Map<String, dynamic>>[];
  String? cursor;
  String? error;
  final tts = FlutterTts();

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final data = await ref.read(apiProvider).feed(cursor: cursor);
      setState(() {
        cards.addAll(((data['items'] as List).cast<Map>()).map((item) => Map<String, dynamic>.from(item)));
        cursor = data['next_cursor'] as String?;
        error = null;
      });
    } catch (err) {
      setState(() => error = 'Could not load wisdom just now.');
    }
  }

  @override
  Widget build(BuildContext context) {
    if (error != null && cards.isEmpty) {
      return Center(child: TextButton(onPressed: _load, child: Text(error!)));
    }
    return PageView.builder(
      scrollDirection: Axis.vertical,
      itemCount: cards.length,
      onPageChanged: (index) async {
        if (index >= cards.length - 2 && cursor != null) _load();
        final store = ref.read(storeProvider);
        var token = await store.readToken();
        token ??= await ref.read(apiProvider).guest();
        await store.saveToken(token);
        await ref.read(apiProvider).progress(token, cards[index]['id'] as String);
      },
      itemBuilder: (context, index) {
        final card = cards[index];
        return WisdomCardView(
          card: card,
          onListen: () => tts.speak('${card['headline'] ?? ''} ${card['simple_meaning']?['body'] ?? card['original_text']}'),
          onShare: () => SharePlus.instance.share(ShareParams(text: '${card['headline'] ?? card['stable_ref']}\n\n${card['simple_meaning']?['body'] ?? card['original_text']}')),
          onStudy: () => context.push('/study/${card['id']}'),
          onBookmark: () async {
            final store = ref.read(storeProvider);
            var token = await store.readToken();
            token ??= await ref.read(apiProvider).guest();
            await store.saveToken(token);
            await ref.read(apiProvider).bookmark(token, card['id'] as String);
            if (context.mounted) {
              ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Saved')));
            }
          },
        );
      },
    );
  }
}

class WisdomCardView extends StatefulWidget {
  const WisdomCardView({
    super.key,
    required this.card,
    required this.onListen,
    required this.onShare,
    required this.onStudy,
    required this.onBookmark,
  });

  final Map<String, dynamic> card;
  final VoidCallback onListen;
  final VoidCallback onShare;
  final VoidCallback onStudy;
  final VoidCallback onBookmark;

  @override
  State<WisdomCardView> createState() => _WisdomCardViewState();
}

class _WisdomCardViewState extends State<WisdomCardView> {
  bool showOriginal = false;

  @override
  Widget build(BuildContext context) {
    final card = widget.card;
    final reviewed = card['visual_status'] == 'approved_pilot';
    final meaning = (card['simple_meaning'] as Map?)?['body'] as String?;
    return ColoredBox(
      color: WwColors.ivory,
      child: SafeArea(
        child: Padding(
          padding: const EdgeInsets.fromLTRB(16, 12, 16, 16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Expanded(
                flex: showOriginal ? 8 : 11,
                child: ClipRRect(
                  borderRadius: BorderRadius.circular(24),
                  child: Image.network(
                    assetUrl((card['visual_asset_url'] ?? card['background_image']) as String?),
                    fit: BoxFit.cover,
                    width: double.infinity,
                  ),
                ),
              ),
              const SizedBox(height: 14),
              Text('${card['work']['title']} · ${card['stable_ref']}', style: const TextStyle(color: WwColors.gold)),
              const SizedBox(height: 8),
              Text(
                reviewed ? (card['headline'] as String? ?? '') : (card['original_text'] as String),
                style: TextStyle(
                  color: WwColors.forest,
                  fontFamily: reviewed ? 'NotoSerif' : 'NotoSerifTamil',
                  fontSize: 28,
                  height: 1.2,
                ),
              ),
              const SizedBox(height: 8),
              Text(
                reviewed ? (meaning ?? '') : 'A reviewed modern explanation for this teaching is still in editorial review.',
                style: const TextStyle(color: Color(0xFF1C2420), fontSize: 16, height: 1.4),
              ),
              if (reviewed && !showOriginal && card['practical_takeaway'] != null) ...[
                const SizedBox(height: 8),
                Text(card['practical_takeaway'] as String, style: const TextStyle(color: WwColors.forest, fontSize: 16)),
              ],
              if (reviewed && showOriginal) ...[
                const SizedBox(height: 8),
                Text(card['original_text'] as String, style: const TextStyle(fontFamily: 'NotoSerifTamil', fontSize: 18, height: 1.35)),
              ],
              const SizedBox(height: 12),
              if (reviewed)
                Align(
                  alignment: Alignment.centerLeft,
                  child: TextButton(
                    onPressed: () => setState(() => showOriginal = !showOriginal),
                    child: Text(showOriginal ? 'Hide original' : 'Original verse'),
                  ),
                ),
              Row(
                children: [
                  IconButton(onPressed: widget.onBookmark, icon: const Icon(Icons.bookmark_border), tooltip: 'Bookmark'),
                  IconButton(onPressed: widget.onListen, icon: const Icon(Icons.volume_up_outlined), tooltip: 'Listen'),
                  IconButton(onPressed: widget.onShare, icon: const Icon(Icons.ios_share), tooltip: 'Share'),
                  const Spacer(),
                  TextButton(onPressed: widget.onStudy, child: const Text('Deep study')),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class StudyScreen extends ConsumerWidget {
  const StudyScreen({super.key, required this.id});
  final String id;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return FutureBuilder(
      future: ref.read(apiProvider).study(id),
      builder: (context, snapshot) {
        if (!snapshot.hasData) {
          return const Scaffold(body: Center(child: CircularProgressIndicator()));
        }
        final data = snapshot.data!;
        final sections = (data['sections'] as List).cast<Map>();
        return Scaffold(
          appBar: AppBar(title: const Text('Deep study')),
          body: ListView(
            padding: const EdgeInsets.all(20),
            children: [
              Text(data['disclaimer'] as String? ?? ''),
              const SizedBox(height: 16),
              for (final section in sections) ...[
                Text((section['source_kind'] as String).toUpperCase(), style: const TextStyle(color: WwColors.sage, letterSpacing: 1.2)),
                Text(section['id'] as String, style: Theme.of(context).textTheme.headlineMedium),
                if (section['body'] != null) Padding(padding: const EdgeInsets.only(top: 8, bottom: 20), child: Text(section['body'] as String)),
                if (section['items'] != null)
                  Padding(
                    padding: const EdgeInsets.only(bottom: 20),
                    child: Text(const JsonEncoder.withIndent('  ').convert(section['items'])),
                  ),
              ],
            ],
          ),
        );
      },
    );
  }
}

class LibraryScreen extends ConsumerWidget {
  const LibraryScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return FutureBuilder(
      future: ref.read(apiProvider).chapters('work.thirukkural'),
      builder: (context, snapshot) {
        final items = (snapshot.data?['items'] as List?) ?? [];
        return ListView(
          padding: const EdgeInsets.all(20),
          children: [
            Text('Library', style: Theme.of(context).textTheme.headlineLarge),
            const SizedBox(height: 12),
            for (final item in items)
              ListTile(
                title: Text(item['title_original'] as String? ?? '', style: const TextStyle(fontFamily: 'NotoSerifTamil')),
                subtitle: Text(item['title_en'] as String? ?? ''),
              ),
          ],
        );
      },
    );
  }
}

class DiscoverScreen extends ConsumerStatefulWidget {
  const DiscoverScreen({super.key});
  @override
  ConsumerState<DiscoverScreen> createState() => _DiscoverScreenState();
}

class _DiscoverScreenState extends ConsumerState<DiscoverScreen> {
  final controller = TextEditingController();
  List items = [];

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.all(20),
      child: Column(
        children: [
          TextField(
            controller: controller,
            decoration: const InputDecoration(hintText: 'Search teachings'),
            onSubmitted: (value) async {
              final data = await ref.read(apiProvider).search(value);
              setState(() => items = data['items'] as List);
            },
          ),
          Expanded(
            child: ListView(
              children: [
                for (final item in items)
                  ListTile(
                    title: Text(item['stable_ref'] as String),
                    subtitle: Text(item['original_text'] as String, maxLines: 2),
                    onTap: () => context.push('/study/${item['id']}'),
                  ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class JourneyScreen extends StatelessWidget {
  const JourneyScreen({super.key});
  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.all(24),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('My Journey', style: Theme.of(context).textTheme.headlineLarge),
          const SizedBox(height: 12),
          const Text('Your reading is kept on this device. Nothing here measures virtue or health.'),
        ],
      ),
    );
  }
}

class PlaceholderScreen extends StatelessWidget {
  const PlaceholderScreen({super.key, required this.title, required this.body});
  final String title;
  final String body;
  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.all(24),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(title, style: Theme.of(context).textTheme.headlineLarge),
          const SizedBox(height: 12),
          Text(body),
        ],
      ),
    );
  }
}
