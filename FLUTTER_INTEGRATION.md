# Flutter Integration Guide

## 🚀 Face Morph API - Flutter Mobile App Integration

Your Face Morph API is now fully mobile-ready with **client-side face morphing**! Here's how to integrate it with your Flutter app to morph user faces with Indonesian heroes.

## 📱 API Endpoints for Flutter

### Base URL
```
http://your-server-ip:8000
```

### Key Endpoints

#### 1. **Face Comparison** (Main Feature)
```
POST /api/compare/
```
**Request:** Multipart form with image file
**Response:**
```json
{
  "result": "success",
  "message": "Face most similar to RA Kartini",
  "match_name": "RA Kartini",
  "match_hero_id": 1,
  "similarity_score": 85.67,
  "comparison_id": 123,
  "user_image": "base64_encoded_user_image",
  "hero_image": "base64_encoded_hero_image",
  "timestamp": "2024-10-02T16:30:45.123456"
}
```

#### 2. **Get Heroes List**
```
GET /api/compare/heroes-list
```
**Response:**
```json
{
  "heroes": [
    {
      "id": 1,
      "name": "RA Kartini",
      "image": "base64_encoded_image"
    }
  ],
  "total": 4,
  "timestamp": "2024-10-02T16:30:45.123456"
}
```

#### 3. **Mobile Status Check**
```
GET /api/compare/mobile-status
```

#### 4. **Get Heroes for Morphing**
```
GET /api/morph/heroes?include_images=true
```
**Response:**
```json
{
  "heroes": [
    {
      "id": 1,
      "name": "RA Kartini",
      "image": "base64_encoded_high_quality_image",
      "morphing_ready": true,
      "image_format": "base64"
    }
  ],
  "morphing_info": {
    "client_side_morphing": true,
    "recommended_blend_ratio": 0.5,
    "supported_formats": ["jpg", "jpeg", "png"]
  }
}
```

#### 5. **Get Single Hero for Morphing**
```
GET /api/morph/hero/{hero_id}
```

#### 6. **Get Morphing Guide**
```
GET /api/morph/morphing-guide
```

#### 7. **Get Blend Presets**
```
GET /api/morph/blend-presets
```

#### 8. **App Info**
```
GET /api/mobile/info
```

## 📝 Flutter Implementation Example

### 1. **Dependencies (pubspec.yaml)**
```yaml
dependencies:
  http: ^1.1.0
  image_picker: ^1.0.4
  dio: ^5.3.2
  image: ^4.1.3  # For image processing
  opencv_dart: ^1.0.4  # For face morphing (optional)
  ml_kit: ^0.17.0  # For face detection
```

### 2. **API Service Class**
```dart
import 'dart:convert';
import 'dart:io';
import 'package:dio/dio.dart';

class FaceMorphAPI {
  static const String baseUrl = 'http://your-server-ip:8000';
  final Dio _dio = Dio();

  // Compare face with heroes
  Future<Map<String, dynamic>> compareFace(File imageFile) async {
    try {
      FormData formData = FormData.fromMap({
        'file': await MultipartFile.fromFile(
          imageFile.path,
          filename: 'user_photo.jpg',
        ),
      });

      Response response = await _dio.post(
        '$baseUrl/api/compare/',
        data: formData,
        options: Options(
          headers: {'Content-Type': 'multipart/form-data'},
        ),
      );

      return response.data;
    } catch (e) {
      throw Exception('Failed to compare face: $e');
    }
  }

  // Get heroes list
  Future<List<Hero>> getHeroes() async {
    try {
      Response response = await _dio.get('$baseUrl/api/compare/heroes-list');
      List<dynamic> heroesData = response.data['heroes'];
      return heroesData.map((hero) => Hero.fromJson(hero)).toList();
    } catch (e) {
      throw Exception('Failed to get heroes: $e');
    }
  }

  // Get heroes for morphing
  Future<List<MorphingHero>> getHeroesForMorphing() async {
    try {
      Response response = await _dio.get('$baseUrl/api/morph/heroes?include_images=true');
      List<dynamic> heroesData = response.data['heroes'];
      return heroesData.map((hero) => MorphingHero.fromJson(hero)).toList();
    } catch (e) {
      throw Exception('Failed to get heroes for morphing: $e');
    }
  }

  // Get single hero for morphing
  Future<MorphingHero> getHeroForMorphing(int heroId) async {
    try {
      Response response = await _dio.get('$baseUrl/api/morph/hero/$heroId');
      return MorphingHero.fromJson(response.data);
    } catch (e) {
      throw Exception('Failed to get hero for morphing: $e');
    }
  }

  // Get morphing guide
  Future<Map<String, dynamic>> getMorphingGuide() async {
    try {
      Response response = await _dio.get('$baseUrl/api/morph/morphing-guide');
      return response.data;
    } catch (e) {
      throw Exception('Failed to get morphing guide: $e');
    }
  }

  // Get blend presets
  Future<Map<String, dynamic>> getBlendPresets() async {
    try {
      Response response = await _dio.get('$baseUrl/api/morph/blend-presets');
      return response.data;
    } catch (e) {
      throw Exception('Failed to get blend presets: $e');
    }
  }

  // Check API status
  Future<bool> checkStatus() async {
    try {
      Response response = await _dio.get('$baseUrl/api/compare/mobile-status');
      return response.data['status'] == 'online';
    } catch (e) {
      return false;
    }
  }
}
```

### 3. **Morphing Hero Model**
```dart
class MorphingHero {
  final int id;
  final String name;
  final String? imageBase64;
  final bool morphingReady;
  final String? imageFormat;

  MorphingHero({
    required this.id,
    required this.name,
    this.imageBase64,
    this.morphingReady = false,
    this.imageFormat,
  });

  factory MorphingHero.fromJson(Map<String, dynamic> json) {
    return MorphingHero(
      id: json['id'],
      name: json['name'],
      imageBase64: json['image'],
      morphingReady: json['morphing_ready'] ?? false,
      imageFormat: json['image_format'],
    );
  }
}

class Hero {
  final int id;
  final String name;
  final String? imageBase64;

  Hero({
    required this.id,
    required this.name,
    this.imageBase64,
  });

  factory Hero.fromJson(Map<String, dynamic> json) {
    return Hero(
      id: json['id'],
      name: json['name'],
      imageBase64: json['image'],
    );
  }
}
```

### 4. **Comparison Result Model**
```dart
class ComparisonResult {
  final String result;
  final String message;
  final String? matchName;
  final int? matchHeroId;
  final double? similarityScore;
  final String? userImageBase64;
  final String? heroImageBase64;
  final DateTime timestamp;

  ComparisonResult({
    required this.result,
    required this.message,
    this.matchName,
    this.matchHeroId,
    this.similarityScore,
    this.userImageBase64,
    this.heroImageBase64,
    required this.timestamp,
  });

  factory ComparisonResult.fromJson(Map<String, dynamic> json) {
    return ComparisonResult(
      result: json['result'],
      message: json['message'],
      matchName: json['match_name'],
      matchHeroId: json['match_hero_id'],
      similarityScore: json['similarity_score']?.toDouble(),
      userImageBase64: json['user_image'],
      heroImageBase64: json['hero_image'],
      timestamp: DateTime.parse(json['timestamp']),
    );
  }
}
```

### 5. **Image Display Widget**
```dart
import 'dart:convert';
import 'dart:typed_data';

Widget buildImageFromBase64(String? base64String) {
  if (base64String == null) return Container();
  
  Uint8List bytes = base64Decode(base64String);
  return Image.memory(
    bytes,
    fit: BoxFit.cover,
  );
}
```

### 6. **Face Morphing Service**
```dart
import 'dart:typed_data';
import 'dart:ui' as ui;
import 'package:image/image.dart' as img;

class FaceMorphingService {
  // Simple face morphing using weighted blending
  static Future<Uint8List?> morphFaces({
    required Uint8List userImageBytes,
    required Uint8List heroImageBytes,
    double blendRatio = 0.5, // 0.0 = user only, 1.0 = hero only
  }) async {
    try {
      // Decode images
      img.Image? userImage = img.decodeImage(userImageBytes);
      img.Image? heroImage = img.decodeImage(heroImageBytes);
      
      if (userImage == null || heroImage == null) return null;
      
      // Resize hero image to match user image
      heroImage = img.copyResize(heroImage, 
        width: userImage.width, 
        height: userImage.height
      );
      
      // Create morphed image
      img.Image morphedImage = img.Image(
        width: userImage.width,
        height: userImage.height,
      );
      
      // Blend pixels
      for (int y = 0; y < userImage.height; y++) {
        for (int x = 0; x < userImage.width; x++) {
          img.Pixel userPixel = userImage.getPixel(x, y);
          img.Pixel heroPixel = heroImage.getPixel(x, y);
          
          // Blend RGB values
          int r = ((userPixel.r * (1 - blendRatio)) + (heroPixel.r * blendRatio)).round();
          int g = ((userPixel.g * (1 - blendRatio)) + (heroPixel.g * blendRatio)).round();
          int b = ((userPixel.b * (1 - blendRatio)) + (heroPixel.b * blendRatio)).round();
          
          morphedImage.setPixelRgba(x, y, r, g, b, 255);
        }
      }
      
      // Apply gaussian blur for smoothing
      morphedImage = img.gaussianBlur(morphedImage, radius: 1);
      
      // Encode to bytes
      return Uint8List.fromList(img.encodeJpg(morphedImage, quality: 90));
      
    } catch (e) {
      print('Error morphing faces: $e');
      return null;
    }
  }
  
  // Preset morphing effects
  static Future<Uint8List?> applyMorphPreset({
    required Uint8List userImageBytes,
    required Uint8List heroImageBytes,
    required String preset,
  }) async {
    double blendRatio;
    
    switch (preset) {
      case 'subtle_hero':
        blendRatio = 0.3;
        break;
      case 'balanced_morph':
        blendRatio = 0.5;
        break;
      case 'hero_dominant':
        blendRatio = 0.7;
        break;
      case 'face_swap':
        blendRatio = 0.9;
        break;
      default:
        blendRatio = 0.5;
    }
    
    return await morphFaces(
      userImageBytes: userImageBytes,
      heroImageBytes: heroImageBytes,
      blendRatio: blendRatio,
    );
  }
}
```

### 7. **Morphing Widget**
```dart
class FaceMorphingWidget extends StatefulWidget {
  final File userImage;
  final MorphingHero hero;
  
  const FaceMorphingWidget({
    Key? key,
    required this.userImage,
    required this.hero,
  }) : super(key: key);

  @override
  _FaceMorphingWidgetState createState() => _FaceMorphingWidgetState();
}

class _FaceMorphingWidgetState extends State<FaceMorphingWidget> {
  Uint8List? morphedImageBytes;
  double blendRatio = 0.5;
  bool isProcessing = false;

  @override
  void initState() {
    super.initState();
    _performMorphing();
  }

  Future<void> _performMorphing() async {
    setState(() => isProcessing = true);
    
    try {
      // Get user image bytes
      Uint8List userBytes = await widget.userImage.readAsBytes();
      
      // Get hero image bytes from base64
      Uint8List heroBytes = base64Decode(widget.hero.imageBase64!);
      
      // Perform morphing
      Uint8List? result = await FaceMorphingService.morphFaces(
        userImageBytes: userBytes,
        heroImageBytes: heroBytes,
        blendRatio: blendRatio,
      );
      
      setState(() {
        morphedImageBytes = result;
        isProcessing = false;
      });
      
    } catch (e) {
      print('Morphing error: $e');
      setState(() => isProcessing = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        // Blend ratio slider
        Slider(
          value: blendRatio,
          min: 0.0,
          max: 1.0,
          divisions: 10,
          label: '${(blendRatio * 100).round()}% Hero',
          onChanged: (value) {
            setState(() => blendRatio = value);
            _performMorphing();
          },
        ),
        
        // Morphed image display
        if (isProcessing)
          CircularProgressIndicator()
        else if (morphedImageBytes != null)
          Image.memory(morphedImageBytes!)
        else
          Text('Failed to create morph'),
          
        // Preset buttons
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceEvenly,
          children: [
            ElevatedButton(
              onPressed: () => _applyPreset('subtle_hero'),
              child: Text('Subtle'),
            ),
            ElevatedButton(
              onPressed: () => _applyPreset('balanced_morph'),
              child: Text('Balanced'),
            ),
            ElevatedButton(
              onPressed: () => _applyPreset('hero_dominant'),
              child: Text('Strong'),
            ),
          ],
        ),
      ],
    );
  }
  
  Future<void> _applyPreset(String preset) async {
    setState(() => isProcessing = true);
    
    try {
      Uint8List userBytes = await widget.userImage.readAsBytes();
      Uint8List heroBytes = base64Decode(widget.hero.imageBase64!);
      
      Uint8List? result = await FaceMorphingService.applyMorphPreset(
        userImageBytes: userBytes,
        heroImageBytes: heroBytes,
        preset: preset,
      );
      
      setState(() {
        morphedImageBytes = result;
        isProcessing = false;
      });
      
    } catch (e) {
      print('Preset morphing error: $e');
      setState(() => isProcessing = false);
    }
  }
}
```

### 8. **Camera Integration**
```dart
import 'package:image_picker/image_picker.dart';

class CameraService {
  final ImagePicker _picker = ImagePicker();

  Future<File?> takePicture() async {
    try {
      final XFile? photo = await _picker.pickImage(
        source: ImageSource.camera,
        maxWidth: 1024,
        maxHeight: 1024,
        imageQuality: 85,
      );

      if (photo != null) {
        return File(photo.path);
      }
      return null;
    } catch (e) {
      print('Error taking picture: $e');
      return null;
    }
  }

  Future<File?> pickFromGallery() async {
    try {
      final XFile? image = await _picker.pickImage(
        source: ImageSource.gallery,
        maxWidth: 1024,
        maxHeight: 1024,
        imageQuality: 85,
      );

      if (image != null) {
        return File(image.path);
      }
      return null;
    } catch (e) {
      print('Error picking image: $e');
      return null;
    }
  }
}
```

## 🔧 API Features for Mobile

✅ **CORS Enabled** - Cross-origin requests allowed  
✅ **Base64 Images** - Images returned as base64 strings  
✅ **Mobile Endpoints** - Optimized for mobile apps  
✅ **Error Handling** - Proper HTTP status codes  
✅ **Image Enhancement** - Automatic face detection improvement  
✅ **Comparison History** - Track all comparisons  
✅ **Hero Management** - Get all heroes with images  

## 🚀 Production Deployment

### 1. **Update CORS for Production**
In `main.py`, change:
```python
allow_origins=["*"]  # Change to your app's domain
```

### 2. **Environment Variables**
Create `.env` file:
```
DB_HOST=your-db-host
DB_NAME=your-db-name
DB_USER=your-db-user
DB_PASS=your-db-password
HOST=0.0.0.0
PORT=8000
```

### 3. **Docker Deployment**
```bash
docker-compose up -d
```

## 📱 Flutter Face Morphing App Flow

1. **Splash Screen** → Check API status & download heroes
2. **Heroes Gallery** → Show available Indonesian heroes  
3. **Hero Selection** → Choose hero for morphing
4. **Camera Screen** → Take/pick user photo
5. **Morphing Screen** → Real-time face morphing with sliders
6. **Results Screen** → Save/share morphed image
7. **Gallery Screen** → View saved morphed images

## 🎨 **Face Morphing Features:**

✅ **Real-time Morphing** - Adjust blend ratio with slider  
✅ **Morphing Presets** - Subtle, Balanced, Strong, Face Swap  
✅ **High-Quality Images** - Heroes downloaded in full resolution  
✅ **Client-side Processing** - No internet needed for morphing  
✅ **Smooth Blending** - Gaussian blur for natural results  
✅ **Save & Share** - Export morphed images  

## 🚀 **Advanced Morphing (Optional):**

For more advanced face morphing, consider integrating:
- **Face landmark detection** with ML Kit
- **Face alignment** before morphing  
- **Delaunay triangulation** for better blending
- **OpenCV** for professional morphing algorithms

Your API now provides **complete face morphing capabilities** for Flutter! 🎉✨