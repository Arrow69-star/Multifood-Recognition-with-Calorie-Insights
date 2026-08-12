import 'dart:convert';
import 'dart:io';
import 'package:http/http.dart' as http;

class FoodVisionApiService {
  final String baseUrl;

  FoodVisionApiService({this.baseUrl = "http://10.0.2.2:8000"}); // 10.0.2.2 for Android emulator

  /// Uploads image file and returns full 7-layer pipeline analysis JSON
  Future<Map<String, dynamic>> predictFoodImage({
    required File imageFile,
    double? weightKg,
    double? heightCm,
    int? age,
    String gender = "male",
    String goal = "maintenance",
  }) async {
    final uri = Uri.parse("$baseUrl/api/v1/predict");
    final request = http.MultipartRequest("POST", uri);

    request.files.add(
      await http.MultipartFile.fromPath("file", imageFile.path),
    );

    if (weightKg != null) request.fields['weight_kg'] = weightKg.toString();
    if (heightCm != null) request.fields['height_cm'] = heightCm.toString();
    if (age != null) request.fields['age'] = age.toString();
    request.fields['gender'] = gender;
    request.fields['goal'] = goal;

    final streamedResponse = await request.send();
    final response = await http.Response.fromStream(streamedResponse);

    if (response.statusCode == 200) {
      return jsonDecode(response.body);
    } else {
      throw Exception("Failed to analyze image: ${response.body}");
    }
  }

  /// Calculates BMI, BMR, TDEE, and Target Macros
  Future<Map<String, dynamic>> calculateHealthProfile({
    required double weightKg,
    required double heightCm,
    required int ageYears,
    String gender = "male",
    String activityLevel = "moderate",
    String goal = "weight_loss",
  }) async {
    final uri = Uri.parse("$baseUrl/api/v1/health/calculate");
    final response = await http.post(
      uri,
      headers: {"Content-Type": "application/json"},
      body: jsonEncode({
        "weight_kg": weightKg,
        "height_cm": heightCm,
        "age_years": ageYears,
        "gender": gender,
        "activity_level": activityLevel,
        "goal": goal,
      }),
    );

    if (response.statusCode == 200) {
      return jsonDecode(response.body);
    } else {
      throw Exception("Failed to calculate health profile: ${response.body}");
    }
  }
}
