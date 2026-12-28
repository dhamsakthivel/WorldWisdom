import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:path/path.dart';
import 'package:sqflite/sqflite.dart';

class LocalStore {
  LocalStore();

  final _secure = const FlutterSecureStorage();
  Database? _db;

  Future<Database> db() async {
    if (_db != null) return _db!;
    final path = join(await getDatabasesPath(), 'world_wisdom.db');
    _db = await openDatabase(
      path,
      version: 1,
      onCreate: (database, _) async {
        await database.execute('CREATE TABLE prefs (key TEXT PRIMARY KEY, value TEXT)');
        await database.execute('CREATE TABLE bookmarks (passage_id TEXT PRIMARY KEY, payload TEXT)');
        await database.execute('CREATE TABLE progress (id INTEGER PRIMARY KEY, passage_id TEXT, ordinal INTEGER)');
      },
    );
    return _db!;
  }

  Future<void> setPref(String key, String value) async {
    final database = await db();
    await database.insert('prefs', {'key': key, 'value': value}, conflictAlgorithm: ConflictAlgorithm.replace);
  }

  Future<String?> getPref(String key) async {
    try {
      final database = await db();
      final rows = await database.query('prefs', where: 'key = ?', whereArgs: [key]);
      if (rows.isEmpty) return null;
      return rows.first['value'] as String?;
    } catch (_) {
      return null;
    }
  }

  Future<void> saveToken(String token) => _secure.write(key: 'guest_token', value: token);
  Future<String?> readToken() => _secure.read(key: 'guest_token');
}
