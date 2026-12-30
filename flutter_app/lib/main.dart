// Pneumonia Detection Flutter app — প্রতিটা line-এ বাংলা comment।
// এই app নিজে model চালায় না; একই FastAPI backend-এর /predict API call করে (website-এর মতোই)।
import 'dart:convert'; // JSON উত্তর পড়তে dart:convert লাগবে।
import 'dart:io'; // বেছে নেওয়া ছবির File ব্যবহার করতে dart:io লাগবে।

import 'package:flutter/material.dart'; // Flutter UI বানানোর মূল package।
import 'package:http/http.dart' as http; // API-তে ছবি পাঠাতে http package।
import 'package:image_picker/image_picker.dart'; // gallery/camera থেকে ছবি বাছতে image_picker।

// FastAPI server-এর ঠিকানা — গুরুত্বপূর্ণ note:
// Android emulator থেকে PC-র localhost পেতে 10.0.2.2 ব্যবহার করতে হয়।
// আসল phone-এ test করলে PC-র Wi-Fi IP বসাতে হবে, যেমন http://192.168.1.5:8000
// Server deploy হলে এখানে সেই public URL বসবে।
const String apiBaseUrl = 'http://10.0.2.2:8000'; // API base address (emulator-এর জন্য)।

void main() { // app শুরু হওয়ার জায়গা।
  runApp(const PneumoniaApp()); // মূল app widget চালু করা হচ্ছে।
} // main function শেষ।

class PneumoniaApp extends StatelessWidget { // পুরো app-এর মূল widget।
  const PneumoniaApp({super.key}); // constructor; key উপরের widget থেকে আসে।

  @override // নিচের build method parent-এরটা বদলে দিচ্ছে।
  Widget build(BuildContext context) { // UI বানানোর method।
    return MaterialApp( // Material Design app শুরু হচ্ছে।
      title: 'Pneumonia Detection', // app-এর title।
      debugShowCheckedModeBanner: false, // debug banner লুকানো হচ্ছে।
      theme: ThemeData.dark(useMaterial3: true), // dark theme ব্যবহার করা হচ্ছে।
      home: const HomePage(), // প্রথম screen হিসেবে HomePage।
    ); // MaterialApp শেষ।
  } // build method শেষ।
} // PneumoniaApp class শেষ।

class HomePage extends StatefulWidget { // মূল screen; state বদলায় বলে StatefulWidget।
  const HomePage({super.key}); // constructor।

  @override // State তৈরি করার method বদলানো হচ্ছে।
  State<HomePage> createState() => _HomePageState(); // এই screen-এর state object বানানো হচ্ছে।
} // HomePage class শেষ।

class _HomePageState extends State<HomePage> { // HomePage-এর state ও logic এখানে।
  final ImagePicker _picker = ImagePicker(); // ছবি বাছার helper তৈরি করা হচ্ছে।
  File? _imageFile; // বেছে নেওয়া ছবি; শুরুতে null (কোনো ছবি নেই)।
  bool _loading = false; // prediction চলছে কিনা তার flag।
  String? _error; // error message; না থাকলে null।
  Map<String, dynamic>? _result; // API থেকে আসা JSON result; শুরুতে null।

  Future<void> _pickImage(ImageSource source) async { // gallery/camera থেকে ছবি বাছার function।
    final XFile? picked = await _picker.pickImage(source: source); // ছবি বাছা পর্যন্ত অপেক্ষা করা হচ্ছে।
    if (picked == null) return; // user বাতিল করলে কিছু করা হবে না।
    setState(() { // UI নতুন করে আঁকতে setState call করা হচ্ছে।
      _imageFile = File(picked.path); // বেছে নেওয়া ছবি state-এ রাখা হচ্ছে।
      _result = null; // পুরনো result মুছে ফেলা হচ্ছে।
      _error = null; // পুরনো error মুছে ফেলা হচ্ছে।
    }); // setState শেষ।
  } // _pickImage function শেষ।

  Future<void> _predict() async { // FastAPI /predict call করে prediction আনার function।
    if (_imageFile == null) return; // ছবি না থাকলে থামা হচ্ছে।
    setState(() { // loading অবস্থা UI-তে দেখানো হচ্ছে।
      _loading = true; // loading শুরু।
      _error = null; // পুরনো error মোছা হচ্ছে।
    }); // setState শেষ।
    try { // API call-এর চেষ্টা শুরু।
      final uri = Uri.parse('$apiBaseUrl/predict'); // /predict endpoint-এর পুরো URL।
      final request = http.MultipartRequest('POST', uri); // file upload-এর multipart request বানানো হচ্ছে।
      request.files.add(await http.MultipartFile.fromPath('file', _imageFile!.path)); // "file" নামে ছবি যোগ করা হচ্ছে।
      final streamed = await request.send(); // request পাঠিয়ে উত্তর আসা পর্যন্ত অপেক্ষা।
      final response = await http.Response.fromStream(streamed); // উত্তর পুরোটা পড়া হচ্ছে।
      final data = jsonDecode(response.body) as Map<String, dynamic>; // JSON উত্তর Map আকারে পড়া হচ্ছে।
      if (response.statusCode != 200) { // status 200 না হলে error ধরা হচ্ছে।
        throw Exception(data['detail'] ?? 'API error ${response.statusCode}'); // API-র error message ছোড়া হচ্ছে।
      } // error check শেষ।
      setState(() => _result = data); // result state-এ রেখে UI update করা হচ্ছে।
    } catch (e) { // network বা অন্য error হলে এখানে আসবে।
      setState(() => _error = '❌ $e'); // error message UI-তে দেখানো হচ্ছে।
    } finally { // সফল হোক বা error, শেষে চলবেই।
      setState(() => _loading = false); // loading বন্ধ করা হচ্ছে।
    } // try-catch-finally শেষ।
  } // _predict function শেষ।

  @override // UI বানানোর build method।
  Widget build(BuildContext context) { // screen-এর UI এখানে সাজানো হচ্ছে।
    final prediction = _result?['prediction'] as String?; // result থাকলে prediction লেখাটা নেওয়া হচ্ছে।
    final pneumoniaProb = (_result?['pneumonia_probability'] as num?)?.toDouble(); // PNEUMONIA probability।
    final normalProb = (_result?['normal_probability'] as num?)?.toDouble(); // NORMAL probability।
    return Scaffold( // screen-এর মূল কাঠামো।
      appBar: AppBar(title: const Text('🩻 Pneumonia Detection')), // উপরের title bar।
      body: SingleChildScrollView( // content বেশি হলে scroll করা যাবে।
        padding: const EdgeInsets.all(20), // চারপাশে 20px ফাঁকা জায়গা।
        child: Column( // সবকিছু উপর-নিচ সাজানো হচ্ছে।
          crossAxisAlignment: CrossAxisAlignment.stretch, // সব item পুরো width নেবে।
          children: [ // Column-এর ভেতরের item গুলো।
            const Text( // সতর্কতা লেখা।
              '⚠️ Research prototype only — এটি medical diagnosis নয়।', // সতর্কতার মূল লেখা।
              style: TextStyle(color: Colors.amber), // হলুদ রং।
            ), // সতর্কতা শেষ।
            const SizedBox(height: 16), // 16px ফাঁকা জায়গা।
            if (_imageFile != null) // ছবি বাছা থাকলে preview দেখানো হবে।
              ClipRRect( // ছবির কোণ গোল করার widget।
                borderRadius: BorderRadius.circular(12), // 12px গোল কোণ।
                child: Image.file(_imageFile!, height: 320, fit: BoxFit.contain), // বেছে নেওয়া X-ray ছবি।
              ), // preview শেষ।
            const SizedBox(height: 16), // ফাঁকা জায়গা।
            Row( // gallery ও camera button পাশাপাশি।
              children: [ // Row-এর item গুলো।
                Expanded( // button অর্ধেক জায়গা নেবে।
                  child: ElevatedButton.icon( // icon সহ button।
                    onPressed: () => _pickImage(ImageSource.gallery), // click করলে gallery খুলবে।
                    icon: const Icon(Icons.photo_library), // gallery icon।
                    label: const Text('Gallery'), // button-এর লেখা।
                  ), // gallery button শেষ।
                ), // Expanded শেষ।
                const SizedBox(width: 12), // দুই button-এর মাঝে ফাঁকা জায়গা।
                Expanded( // camera button-ও অর্ধেক জায়গা নেবে।
                  child: ElevatedButton.icon( // icon সহ button।
                    onPressed: () => _pickImage(ImageSource.camera), // click করলে camera খুলবে।
                    icon: const Icon(Icons.camera_alt), // camera icon।
                    label: const Text('Camera'), // button-এর লেখা।
                  ), // camera button শেষ।
                ), // Expanded শেষ।
              ], // Row item শেষ।
            ), // Row শেষ।
            const SizedBox(height: 12), // ফাঁকা জায়গা।
            ElevatedButton( // prediction button।
              onPressed: (_imageFile == null || _loading) ? null : _predict, // ছবি না থাকলে বা loading হলে disabled।
              child: Text(_loading ? '⏳ Prediction হচ্ছে…' : 'Prediction নিন'), // অবস্থা অনুযায়ী button লেখা।
            ), // prediction button শেষ।
            if (_loading) const Padding( // loading হলে progress bar দেখানো হবে।
              padding: EdgeInsets.only(top: 16), // উপরে ফাঁকা জায়গা।
              child: LinearProgressIndicator(), // চলমান progress bar।
            ), // loading bar শেষ।
            if (_error != null) Padding( // error থাকলে লাল লেখায় দেখানো হবে।
              padding: const EdgeInsets.only(top: 16), // উপরে ফাঁকা জায়গা।
              child: Text(_error!, style: const TextStyle(color: Colors.redAccent)), // error লেখা।
            ), // error অংশ শেষ।
            if (_result != null) ...[ // result এলে নিচের অংশগুলো দেখানো হবে।
              const SizedBox(height: 24), // ফাঁকা জায়গা।
              Text( // বড় prediction লেখা।
                prediction ?? '', // NORMAL / PNEUMONIA।
                style: TextStyle( // লেখার style।
                  fontSize: 28, // বড় আকার।
                  fontWeight: FontWeight.bold, // মোটা লেখা।
                  color: prediction == 'PNEUMONIA' ? Colors.redAccent : Colors.greenAccent, // PNEUMONIA লাল, NORMAL সবুজ।
                ), // style শেষ।
              ), // prediction লেখা শেষ।
              const SizedBox(height: 12), // ফাঁকা জায়গা।
              _probBar('PNEUMONIA', pneumoniaProb ?? 0, Colors.redAccent), // PNEUMONIA probability bar।
              _probBar('NORMAL', normalProb ?? 0, Colors.greenAccent), // NORMAL probability bar।
              const SizedBox(height: 12), // ফাঁকা জায়গা।
              Text( // model ও threshold তথ্য।
                'Model: ${_result!['model']} | Threshold: ${_result!['threshold']}', // API থেকে আসা তথ্য।
                style: const TextStyle(color: Colors.grey), // ধূসর লেখা।
              ), // তথ্য লেখা শেষ।
              Text( // disclaimer লেখা।
                '⚠️ ${_result!['disclaimer']}', // API থেকে আসা disclaimer।
                style: const TextStyle(color: Colors.amber), // হলুদ লেখা।
              ), // disclaimer শেষ।
            ], // result অংশ শেষ।
          ], // Column item শেষ।
        ), // Column শেষ।
      ), // scroll অংশ শেষ।
    ); // Scaffold শেষ।
  } // build method শেষ।

  Widget _probBar(String label, double prob, Color color) { // probability bar বানানোর helper widget।
    return Padding( // bar-এর চারপাশে ফাঁকা জায়গা।
      padding: const EdgeInsets.symmetric(vertical: 4), // উপর-নিচে 4px ফাঁকা।
      child: Row( // নাম, bar, শতাংশ পাশাপাশি সাজানো।
        children: [ // Row-এর item গুলো।
          SizedBox(width: 110, child: Text(label, style: const TextStyle(fontSize: 13))), // bar-এর নাম।
          Expanded(child: LinearProgressIndicator(value: prob, color: color, minHeight: 14)), // probability অনুযায়ী ভরা bar।
          const SizedBox(width: 10), // bar ও শতাংশের মাঝে ফাঁকা।
          Text('${(prob * 100).toStringAsFixed(2)}%'), // শতাংশ লেখা (2 decimal)।
        ], // Row item শেষ।
      ), // Row শেষ।
    ); // Padding শেষ।
  } // _probBar helper শেষ।
} // _HomePageState class শেষ।
