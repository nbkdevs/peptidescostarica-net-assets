import 'package:material_ui/material_ui.dart';

void main() => runApp(const ColdChainApp());

class ColdChainApp extends StatelessWidget {
  const ColdChainApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Cold-Chain Lab Storage Monitor',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xFF0284C7), brightness: Brightness.dark),
        useMaterial3: true,
      ),
      home: const MonitorHome(),
    );
  }
}

class StorageBand {
  final String label;
  final double minC;
  final double maxC;
  final int baseDays;
  const StorageBand(this.label, this.minC, this.maxC, this.baseDays);
}

const kBands = <String, StorageBand>{
  'fridge': StorageBand('Refrigerated 2-8 C', 2.0, 8.0, 28),
  'freezer': StorageBand('Freezer -25 to -15 C', -25.0, -15.0, 365),
  'ambient': StorageBand('Controlled Ambient 15-25 C', 15.0, 25.0, 7),
};

class MonitorHome extends StatefulWidget {
  const MonitorHome({super.key});
  @override
  State<MonitorHome> createState() => _MonitorHomeState();
}

class _MonitorHomeState extends State<MonitorHome> {
  String _bandKey = 'fridge';
  final _intervalCtrl = TextEditingController(text: '2');
  final _readingsCtrl = TextEditingController(text: '4.1, 4.5, 5.2, 6.8, 8.9, 6.1, 4.4');
  String _status = 'IN_SPEC';
  String _summary = 'Tap Audit Log to evaluate temperature readings.';

  void _audit() {
    final band = kBands[_bandKey]!;
    final interval = double.tryParse(_intervalCtrl.text.trim()) ?? 2.0;
    final vals = _readingsCtrl.text
        .split(RegExp(r'[\s,;]+'))
        .map((s) => double.tryParse(s))
        .whereType<double>()
        .toList();
    if (vals.isEmpty) {
      setState(() {
        _status = 'ERROR';
        _summary = 'Enter at least one numeric Celsius reading.';
      });
      return;
    }
    final mean = vals.reduce((a, b) => a + b) / vals.length;
    final peak = vals.reduce((a, b) => a > b ? a : b);
    final low = vals.reduce((a, b) => a < b ? a : b);
    final outCount = vals.where((v) => v < band.minC || v > band.maxC).length;
    final outHours = outCount * (interval > 0 ? interval : 1.0);
    final status = outHours == 0
        ? 'IN-SPEC'
        : (outHours <= 6.0 ? 'MINOR EXCURSION' : 'MAJOR EXCURSION');
    final days = outHours == 0
        ? '${band.baseDays} days nominal'
        : (outHours <= 6.0 ? '${(band.baseDays * 0.7).round()} days conservative' : 'Re-verify purity');
    setState(() {
      _status = status;
      _summary = 'Band: ${band.label}\n'
          'Readings: ${vals.length} | Mean: ${mean.toStringAsFixed(1)} C | Peak: ${peak.toStringAsFixed(1)} C | Min: ${low.toStringAsFixed(1)} C\n'
          'Out-of-range: ${outHours.toStringAsFixed(1)} h ($outCount/${vals.length})\n'
          'Stability guidance: $days';
    });
  }

  @override
  void initState() {
    super.initState();
    _audit();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Cold-Chain Lab Storage Monitor'),
        actions: [
          IconButton(
            icon: const Icon(Icons.info_outline),
            onPressed: () {
              showAboutDialog(
                context: context,
                applicationName: 'Cold-Chain Lab Storage Monitor',
                applicationVersion: '1.0.0',
                children: const [
                  Text('Offline 2-8 C and -20 C laboratory temperature log auditor and excursion checker.'),
                  SizedBox(height: 8),
                  Text('Reference: https://peptidescostarica.net/'),
                  SizedBox(height: 8),
                  Text('For laboratory research use only. Not medical advice.'),
                ],
              );
            },
          ),
        ],
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            DropdownButtonFormField<String>(
              initialValue: _bandKey,
              decoration: const InputDecoration(labelText: 'Storage Band', border: OutlineInputBorder()),
              items: kBands.entries
                  .map((e) => DropdownMenuItem(value: e.key, child: Text(e.value.label)))
                  .toList(),
              onChanged: (v) => setState(() => _bandKey = v ?? 'fridge'),
            ),
            const SizedBox(height: 12),
            TextField(
              controller: _intervalCtrl,
              keyboardType: const TextInputType.numberWithOptions(decimal: true),
              decoration: const InputDecoration(labelText: 'Sampling Interval (hours)', border: OutlineInputBorder()),
            ),
            const SizedBox(height: 12),
            TextField(
              controller: _readingsCtrl,
              maxLines: 3,
              decoration: const InputDecoration(labelText: 'Temperature Readings (C, comma separated)', border: OutlineInputBorder()),
            ),
            const SizedBox(height: 14),
            FilledButton.icon(
              onPressed: _audit,
              icon: const Icon(Icons.thermostat),
              label: const Text('Audit Temperature Log'),
            ),
            const SizedBox(height: 16),
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(_status, style: Theme.of(context).textTheme.titleMedium),
                    const SizedBox(height: 8),
                    Text(_summary),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 12),
            const Text('For laboratory research use only. Not medical advice.', style: TextStyle(fontSize: 12, color: Colors.grey)),
          ],
        ),
      ),
    );
  }
}
