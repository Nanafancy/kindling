import 'package:flutter/material.dart';
import 'package:kindling_sdk/kindling_sdk.dart';

void main() {
  runApp(const KindlingExampleApp());
}

class KindlingExampleApp extends StatelessWidget {
  const KindlingExampleApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Kindling SDK example',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xffe9692c)),
        useMaterial3: true,
      ),
      home: const SponsorshipDemoPage(),
    );
  }
}

class SponsorshipDemoPage extends StatefulWidget {
  const SponsorshipDemoPage({super.key});

  @override
  State<SponsorshipDemoPage> createState() => _SponsorshipDemoPageState();
}

class _SponsorshipDemoPageState extends State<SponsorshipDemoPage> {
  final _formKey = GlobalKey<FormState>();
  final _apiUrl = TextEditingController(text: 'http://localhost:4000');
  final _apiKey = TextEditingController();
  final _campaignId = TextEditingController(text: '1');
  final _signedXdr = TextEditingController();

  KindlingClient? _pendingClient;
  int? _quotedCampaignId;
  String? _quotedSignedXdr;
  SponsorshipQuote? _quote;
  SubmissionResult? _result;
  Object? _error;
  bool _busy = false;

  @override
  void dispose() {
    _pendingClient?.close();
    _apiUrl.dispose();
    _apiKey.dispose();
    _campaignId.dispose();
    _signedXdr.dispose();
    super.dispose();
  }

  void _invalidateQuote() {
    _pendingClient?.close();
    _pendingClient = null;
    _quotedCampaignId = null;
    _quotedSignedXdr = null;
    if (_quote != null || _result != null || _error != null) {
      setState(() {
        _quote = null;
        _result = null;
        _error = null;
      });
    }
  }

  bool _validate() {
    return _formKey.currentState?.validate() ?? false;
  }

  Future<void> _requestQuote() async {
    if (!_validate()) {
      return;
    }

    _pendingClient?.close();
    setState(() {
      _busy = true;
      _quote = null;
      _result = null;
      _error = null;
    });

    KindlingClient? client;
    try {
      final activeClient = KindlingClient(
        apiUrl: _apiUrl.text.trim(),
        apiKey: _apiKey.text.trim(),
      );
      client = activeClient;
      final campaignId = int.parse(_campaignId.text.trim());
      final signedXdr = _signedXdr.text.trim();
      final quote = await activeClient.quote(
        campaignId: campaignId,
        signedXdr: signedXdr,
      );
      if (!mounted) {
        activeClient.close();
        return;
      }
      setState(() {
        _quote = quote;
        _pendingClient = quote.sponsored ? activeClient : null;
        _quotedCampaignId = quote.sponsored ? campaignId : null;
        _quotedSignedXdr = quote.sponsored ? signedXdr : null;
        _busy = false;
      });
      if (!quote.sponsored) {
        activeClient.close();
      }
    } catch (error) {
      client?.close();
      if (!mounted) {
        return;
      }
      setState(() {
        _error = error;
        _busy = false;
      });
    }
  }

  Future<void> _submit() async {
    final client = _pendingClient;
    final campaignId = _quotedCampaignId;
    final signedXdr = _quotedSignedXdr;
    if (client == null || campaignId == null || signedXdr == null) {
      return;
    }

    setState(() {
      _busy = true;
      _error = null;
      _result = null;
    });
    try {
      final result = await client.submit(
        campaignId: campaignId,
        signedXdr: signedXdr,
      );
      if (!mounted) {
        return;
      }
      setState(() {
        _result = result;
        _busy = false;
        _pendingClient = null;
        _quotedCampaignId = null;
        _quotedSignedXdr = null;
      });
      client.close();
    } catch (error) {
      if (!mounted) {
        client.close();
        return;
      }
      setState(() {
        _error = error;
        _busy = false;
        _pendingClient = null;
        _quotedCampaignId = null;
        _quotedSignedXdr = null;
      });
      client.close();
    }
  }

  @override
  Widget build(BuildContext context) {
    final quote = _quote;
    final canSubmit =
        !_busy && quote?.sponsored == true && _pendingClient != null;

    return Scaffold(
      appBar: AppBar(title: const Text('Kindling sponsorship demo')),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 680),
          child: Form(
            key: _formKey,
            child: ListView(
              padding: const EdgeInsets.all(24),
              children: [
                Text(
                  'Check a signed transaction with a campaign before '
                  'submitting it through the sponsor relayer.',
                  style: Theme.of(context).textTheme.bodyLarge,
                ),
                const SizedBox(height: 20),
                _field(
                  controller: _apiUrl,
                  label: 'API URL',
                  validator: _required,
                  onChanged: (_) => _invalidateQuote(),
                ),
                _field(
                  controller: _apiKey,
                  label: 'API key',
                  obscureText: true,
                  validator: _required,
                  onChanged: (_) => _invalidateQuote(),
                ),
                _field(
                  controller: _campaignId,
                  label: 'Campaign ID',
                  keyboardType: TextInputType.number,
                  validator: _campaignIdValidator,
                  onChanged: (_) => _invalidateQuote(),
                ),
                _field(
                  controller: _signedXdr,
                  label: 'User-signed transaction XDR',
                  maxLines: 4,
                  validator: _required,
                  onChanged: (_) => _invalidateQuote(),
                ),
                const SizedBox(height: 12),
                FilledButton(
                  onPressed: _busy ? null : _requestQuote,
                  child: const Text('Check sponsorship'),
                ),
                if (_busy) ...[
                  const SizedBox(height: 16),
                  const Center(child: CircularProgressIndicator()),
                ],
                if (quote != null) ...[
                  const SizedBox(height: 16),
                  Text(
                    quote.sponsored
                        ? 'This campaign can sponsor the transaction.'
                        : 'This transaction is not eligible for sponsorship.',
                  ),
                ],
                if (quote?.sponsored == true) ...[
                  const SizedBox(height: 8),
                  FilledButton.tonal(
                    onPressed: canSubmit ? _submit : null,
                    child: const Text('Submit sponsored transaction'),
                  ),
                ],
                if (_result case final result?) ...[
                  const SizedBox(height: 16),
                  SelectableText('Submitted transaction: ${result.hash}'),
                ],
                if (_error case final error?) ...[
                  const SizedBox(height: 16),
                  SelectableText(
                    'Request failed: $error',
                    style: TextStyle(color: Theme.of(context).colorScheme.error),
                  ),
                ],
              ],
            ),
          ),
        ),
      ),
    );
  }

  Widget _field({
    required TextEditingController controller,
    required String label,
    required String? Function(String?) validator,
    required ValueChanged<String> onChanged,
    bool obscureText = false,
    int maxLines = 1,
    TextInputType? keyboardType,
  }) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: TextFormField(
        controller: controller,
        decoration: InputDecoration(
          border: const OutlineInputBorder(),
          labelText: label,
          alignLabelWithHint: maxLines > 1,
        ),
        keyboardType: keyboardType,
        enabled: !_busy,
        maxLines: obscureText ? 1 : maxLines,
        obscureText: obscureText,
        validator: validator,
        onChanged: onChanged,
      ),
    );
  }

  String? _required(String? value) {
    if (value == null || value.trim().isEmpty) {
      return 'This field is required.';
    }
    return null;
  }

  String? _campaignIdValidator(String? value) {
    final requiredError = _required(value);
    if (requiredError != null) {
      return requiredError;
    }
    final id = int.tryParse(value!.trim());
    if (id == null || id <= 0) {
      return 'Enter a positive campaign ID.';
    }
    return null;
  }
}
