import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:flutter/material.dart';

void main() => runApp(MaterialApp(
  title: 'Ride recorder',
  theme: ThemeData(colorSchemeSeed: const Color(0xff00746d), useMaterial3: true),
  home: const Recorder(),
));

class Recorder extends StatefulWidget {
  const Recorder({super.key});
  @override
  State<Recorder> createState() => _RecorderState();
}

class _RecorderState extends State<Recorder> {
  final address = TextEditingController(text: const String.fromEnvironment('API_URL'));
  final token = TextEditingController();
  final name = TextEditingController();
  final age = TextEditingController();
  final client = HttpClient()..connectionTimeout = const Duration(seconds: 8);
  List<dynamic> rides = [];
  bool connected = false, busy = false, polling = false;
  int revision = 0;
  String? error;
  Timer? timer;

  Future<String> request(String path, {String method = 'GET', Object? body}) async {
    final uri = Uri.parse(address.text.trim()).resolve(path);
    final req = await client.openUrl(method, uri);
    req.followRedirects = false;
    req.headers.set(HttpHeaders.authorizationHeader, 'Bearer ${token.text.trim()}');
    if (body != null) {
      req.headers.contentType = ContentType.json;
      req.write(jsonEncode(body));
    }
    final response = await req.close().timeout(const Duration(seconds: 12));
    final text = await utf8.decoder.bind(response).join().timeout(const Duration(seconds: 12));
    if (response.statusCode >= 300) {
      throw HttpException('Server returned ${response.statusCode}: $text');
    }
    return text;
  }

  Future<void> refresh() async {
    final expected = revision;
    final list = jsonDecode(await request('/rides')) as List;
    if (expected != revision) return;
    if (mounted) setState(() { rides = list; error = null; });
  }

  Future<void> act(Future<void> Function() action) async {
    if (busy) return;
    revision++;
    setState(() { busy = true; error = null; });
    try {
      await action();
    } catch (e) {
      if (mounted) setState(() => error = e.toString());
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  Future<void> connect() async {
    final uri = Uri.tryParse(address.text.trim());
    if (uri == null || !uri.hasAuthority || !['http','https'].contains(uri.scheme) || token.text.trim().isEmpty) {
      throw const FormatException('Enter the API address and app access token.');
    }
    await refresh();
    if (!mounted) return;
    setState(() => connected = true);
    timer = Timer.periodic(const Duration(seconds: 2), (_) async {
      if (busy || polling) return;
      polling = true;
      try {
        await refresh();
      } catch (e) {
        if (mounted) setState(() => error = 'Status may be outdated. $e');
      } finally {
        polling = false;
      }
    });
  }

  Future<void> start() async {
    final years = int.tryParse(age.text.trim());
    if (name.text.trim().isEmpty || years == null || years < 1 || years > 120) {
      throw const FormatException('Enter a name and an age between 1 and 120.');
    }
    await request('/rides', method: 'POST', body: {'rider_name': name.text.trim(), 'age': years});
    await refresh();
  }

  Future<void> openReport(dynamic ride) async {
    final text = await request(ride['report_url'] as String);
    if (!mounted) return;
    await Navigator.of(context).push(MaterialPageRoute<void>(builder: (_) => Scaffold(
      appBar: AppBar(title: Text("${ride['rider_name']}'s report")),
      body: SafeArea(child: SingleChildScrollView(padding: const EdgeInsets.all(20), child: SelectableText(text))),
    )));
  }

  @override
  void dispose() {
    timer?.cancel();
    client.close(force: true);
    for (final c in [address, token, name, age]) { c.dispose(); }
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final active = rides.where((r) => !['completed', 'failed'].contains(r['status'])).firstOrNull;
    return Scaffold(
      appBar: AppBar(title: const Text('Ride recorder')),
      body: SafeArea(child: ListView(padding: const EdgeInsets.all(20), children: [
        if (!connected) ...[
          TextField(controller: address, keyboardType: TextInputType.url, decoration: const InputDecoration(labelText: 'API address')),
          TextField(controller: token, obscureText: true, decoration: const InputDecoration(labelText: 'App access token')),
          FilledButton(onPressed: busy ? null : () => act(connect), child: const Text('Connect')),
        ] else ...[
          if (active == null) ...[
            TextField(controller: name, maxLength: 100, decoration: const InputDecoration(labelText: 'Rider name')),
            TextField(controller: age, keyboardType: TextInputType.number, decoration: const InputDecoration(labelText: 'Age')),
            FilledButton(onPressed: busy ? null : () => act(start), child: const Text('Start Ride')),
          ] else ...[
            Text("${active['rider_name']} · ${active['status']}", style: Theme.of(context).textTheme.headlineSmall),
            FilledButton(onPressed: busy || !['starting','running'].contains(active['status']) ? null : () => act(() async {
              await request("/rides/${active['id']}/stop", method: 'POST');
              await refresh();
            }), child: const Text('Stop Ride')),
          ],
          const SizedBox(height: 24),
          Text('Ride history', style: Theme.of(context).textTheme.titleLarge),
          if (rides.isEmpty) const Text('Your first ride will appear here.'),
          for (final r in rides) ListTile(
            title: Text("${r['rider_name']} · age ${r['age']}"),
            subtitle: Text("${DateTime.parse(r['created_at']).toLocal().toString().split('.').first}\n${r['error'] ?? r['status']}"),
            trailing: r['report_url'] == null ? null : const Icon(Icons.description_outlined),
            onTap: busy || r['report_url'] == null ? null : () => act(() => openReport(r)),
          ),
        ],
        if (error != null) Text(error!, style: TextStyle(color: Theme.of(context).colorScheme.error)),
      ])),
    );
  }
}
