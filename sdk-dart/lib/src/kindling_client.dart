import 'dart:convert';

import 'package:http/http.dart' as http;

import 'kindling_api_exception.dart';
import 'models/sponsorship_quote.dart';
import 'models/submission_result.dart';

class KindlingClient {
  KindlingClient({
    required String apiUrl,
    required String apiKey,
    http.Client? httpClient,
  })  : _baseUri = _parseBaseUri(apiUrl),
        _apiKey = _validateApiKey(apiKey),
        _httpClient = httpClient ?? http.Client(),
        _ownsHttpClient = httpClient == null;

  final Uri _baseUri;
  final String _apiKey;
  final http.Client _httpClient;
  final bool _ownsHttpClient;

  Future<SponsorshipQuote> quote({
    required int campaignId,
    required String signedXdr,
  }) async {
    _validateRequest(campaignId, signedXdr);
    final response = await _postJson(
      'sponsor/quote',
      campaignId: campaignId,
      signedXdr: signedXdr,
    );
    final sponsored = response['sponsored'];
    if (sponsored is! bool) {
      throw const FormatException(
        'The quote response must include a boolean "sponsored" field.',
      );
    }
    return SponsorshipQuote(sponsored: sponsored);
  }

  Future<SubmissionResult> submit({
    required int campaignId,
    required String signedXdr,
  }) async {
    _validateRequest(campaignId, signedXdr);
    final response = await _postJson(
      'sponsor/submit',
      campaignId: campaignId,
      signedXdr: signedXdr,
    );
    final hash = response['hash'];
    if (hash is! String || hash.trim().isEmpty) {
      throw const FormatException(
        'The submit response must include a non-empty "hash" field.',
      );
    }
    return SubmissionResult(hash: hash);
  }

  Future<Map<String, dynamic>> _postJson(
    String path, {
    required int campaignId,
    required String signedXdr,
  }) async {
    final response = await _httpClient.post(
      _baseUri.resolve(path),
      headers: {
        'Accept': 'application/json',
        'Authorization': 'Bearer $_apiKey',
        'Content-Type': 'application/json',
      },
      body: jsonEncode({
        'campaignId': campaignId,
        'signedXdr': signedXdr,
      }),
    );
    if (response.statusCode < 200 || response.statusCode >= 300) {
      throw KindlingApiException(
        statusCode: response.statusCode,
        message: 'Kindling API request failed.',
      );
    }

    final decoded = jsonDecode(response.body);
    if (decoded is! Map<String, dynamic>) {
      throw const FormatException(
        'The Kindling API response must be a JSON object.',
      );
    }
    return decoded;
  }

  void close() {
    if (_ownsHttpClient) {
      _httpClient.close();
    }
  }

  static Uri _parseBaseUri(String apiUrl) {
    final uri = Uri.tryParse(apiUrl);
    if (uri == null ||
        !uri.hasAuthority ||
        (uri.scheme != 'http' && uri.scheme != 'https') ||
        uri.host.isEmpty ||
        uri.userInfo.isNotEmpty ||
        uri.hasQuery ||
        uri.hasFragment) {
      throw ArgumentError.value(
        apiUrl,
        'apiUrl',
        'Must be an absolute HTTP or HTTPS URL without credentials, query, '
            'or fragment.',
      );
    }
    return uri.toString().endsWith('/')
        ? uri
        : uri.replace(path: '${uri.path}/');
  }

  static String _validateApiKey(String apiKey) {
    if (apiKey.trim().isEmpty) {
      throw ArgumentError.value(apiKey, 'apiKey', 'Must not be empty.');
    }
    return apiKey.trim();
  }

  static void _validateRequest(int campaignId, String signedXdr) {
    if (campaignId <= 0) {
      throw ArgumentError.value(
        campaignId,
        'campaignId',
        'Must be greater than zero.',
      );
    }
    if (signedXdr.trim().isEmpty) {
      throw ArgumentError.value(
        signedXdr,
        'signedXdr',
        'Must not be empty.',
      );
    }
  }
}
