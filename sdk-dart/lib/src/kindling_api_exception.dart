class KindlingApiException implements Exception {
  const KindlingApiException({
    required this.statusCode,
    required this.message,
  });

  final int statusCode;
  final String message;

  @override
  String toString() => 'KindlingApiException($statusCode): $message';
}
