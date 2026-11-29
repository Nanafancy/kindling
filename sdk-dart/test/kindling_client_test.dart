import 'dart:convert';

import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:kindling_sdk/kindling_sdk.dart';
import 'package:test/test.dart';

void main() {
  group('KindlingClient', () {
    test('quotes a transaction using the documented API request', () async {
      late http.Request request;
      final client = KindlingClient(
        apiUrl: 'https://api.example.com',
        apiKey: 'test-key',
        httpClient: MockClient((incoming) async {
          request = incoming;
          return http.Response('{"sponsored":true}', 200);
        }),
      );

      final quote = await client.quote(campaignId: 7, signedXdr: 'signed-xdr');

      expect(request.url.path, '/sponsor/quote');
      expect(request.headers['authorization'], 'Bearer test-key');
      expect(jsonDecode(request.body), {
        'campaignId': 7,
        'signedXdr': 'signed-xdr',
      });
      expect(quote.sponsored, isTrue);
    });

    test('submits a transaction and returns its hash', () async {
      final client = KindlingClient(
        apiUrl: 'https://api.example.com/v1/',
        apiKey: 'test-key',
        httpClient: MockClient((request) async {
          expect(request.url.path, '/v1/sponsor/submit');
          return http.Response('{"hash":"tx-hash"}', 200);
        }),
      );

      final result =
          await client.submit(campaignId: 7, signedXdr: 'signed-xdr');

      expect(result.hash, 'tx-hash');
    });

    test('surfaces non-success HTTP responses', () async {
      final client = KindlingClient(
        apiUrl: 'https://api.example.com',
        apiKey: 'test-key',
        httpClient: MockClient(
          (_) async => http.Response('unavailable', 503),
        ),
      );

      await expectLater(
        client.quote(campaignId: 7, signedXdr: 'signed-xdr'),
        throwsA(
          isA<KindlingApiException>()
              .having((error) => error.statusCode, 'statusCode', 503),
        ),
      );
    });

    test('rejects malformed quote response data', () async {
      final client = KindlingClient(
        apiUrl: 'https://api.example.com',
        apiKey: 'test-key',
        httpClient: MockClient(
          (_) async => http.Response('{"sponsored":"yes"}', 200),
        ),
      );

      await expectLater(
        client.quote(campaignId: 7, signedXdr: 'signed-xdr'),
        throwsFormatException,
      );
    });

    test('rejects invalid campaign IDs before making a request', () async {
      var requested = false;
      final client = KindlingClient(
        apiUrl: 'https://api.example.com',
        apiKey: 'test-key',
        httpClient: MockClient((_) async {
          requested = true;
          return http.Response('{"sponsored":true}', 200);
        }),
      );

      await expectLater(
        client.quote(campaignId: 0, signedXdr: 'signed-xdr'),
        throwsArgumentError,
      );
      expect(requested, isFalse);
    });
  });
}
