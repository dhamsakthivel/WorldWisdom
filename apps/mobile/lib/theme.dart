import 'package:material_ui/material_ui.dart';

class WwColors {
  static const forest = Color(0xFF183B30);
  static const gold = Color(0xFFD4AF64);
  static const ivory = Color(0xFFF6F3EA);
  static const midnight = Color(0xFF172127);
  static const sage = Color(0xFF779B83);
}

ThemeData buildTheme({required bool dark}) {
  final scheme = ColorScheme(
    brightness: dark ? Brightness.dark : Brightness.light,
    primary: WwColors.forest,
    onPrimary: WwColors.ivory,
    secondary: WwColors.gold,
    onSecondary: WwColors.forest,
    error: const Color(0xFF8C3A32),
    onError: WwColors.ivory,
    surface: dark ? WwColors.midnight : WwColors.ivory,
    onSurface: dark ? WwColors.ivory : const Color(0xFF1C2420),
  );
  return ThemeData(
    colorScheme: scheme,
    scaffoldBackgroundColor: scheme.surface,
    fontFamily: 'NotoSans',
    useMaterial3: true,
    textTheme: const TextTheme(
      headlineLarge: TextStyle(fontFamily: 'NotoSerif', fontSize: 34, height: 1.2),
      headlineMedium: TextStyle(fontFamily: 'NotoSerif', fontSize: 26, height: 1.25),
      bodyLarge: TextStyle(fontSize: 16, height: 1.45),
    ),
  );
}
