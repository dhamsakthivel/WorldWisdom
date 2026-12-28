import 'package:dio/dio.dart';

const apiBase = String.fromEnvironment('API_BASE', defaultValue: 'http://localhost:8000');

class WisdomApi {
  WisdomApi() : _dio = Dio(BaseOptions(baseUrl: apiBase, connectTimeout: const Duration(seconds: 8)));

  final Dio _dio;

  Future<Map<String, dynamic>> feed({String mode = 'sequential', String? cursor, String lang = 'en'}) async {
    final response = await _dio.get('/v1/feed', queryParameters: {
      'mode': mode,
      'lang': lang,
      'limit': 8,
      'cursor': ?cursor,
    });
    return Map<String, dynamic>.from(response.data as Map);
  }

  Future<Map<String, dynamic>> study(String id) async {
    final response = await _dio.get('/v1/passages/$id/study');
    return Map<String, dynamic>.from(response.data as Map);
  }

  Future<Map<String, dynamic>> works() async {
    final response = await _dio.get('/v1/works');
    return Map<String, dynamic>.from(response.data as Map);
  }

  Future<Map<String, dynamic>> chapters(String workId) async {
    final response = await _dio.get('/v1/works/$workId/chapters');
    return Map<String, dynamic>.from(response.data as Map);
  }

  Future<Map<String, dynamic>> search(String q) async {
    final response = await _dio.get('/v1/search', queryParameters: {'q': q});
    return Map<String, dynamic>.from(response.data as Map);
  }

  Future<String> guest() async {
    final response = await _dio.post('/v1/guest/session');
    return (response.data as Map)['token'] as String;
  }

  Future<void> bookmark(String token, String passageId) async {
    await _dio.post('/v1/bookmarks', data: {'passage_id': passageId}, options: Options(headers: {'Authorization': 'Bearer $token'}));
  }

  Future<List<dynamic>> bookmarks(String token) async {
    final response = await _dio.get('/v1/bookmarks', options: Options(headers: {'Authorization': 'Bearer $token'}));
    return (response.data as Map)['items'] as List<dynamic>;
  }

  Future<void> progress(String token, String passageId) async {
    await _dio.post('/v1/progress', data: {'passage_id': passageId}, options: Options(headers: {'Authorization': 'Bearer $token'}));
  }
}

String assetUrl(String? path) {
  if (path == null || path.isEmpty) return '$apiBase/assets/images/bg-monsoon-fields.jpg';
  if (path.startsWith('http')) return path;
  return '$apiBase$path';
}
