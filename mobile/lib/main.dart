import 'dart:convert';
import 'dart:io';

import 'package:fl_chart/fl_chart.dart';
import 'package:flutter/material.dart';

void main() => runApp(const MaterialApp(home: HealthyDay()));

class HealthyDay extends StatefulWidget {
  const HealthyDay({super.key});

  @override
  State<HealthyDay> createState() => _HealthyDayState();
}

class _HealthyDayState extends State<HealthyDay> {
  final name = TextEditingController();
  final day = TextEditingController();
  final value = TextEditingController();
  final address = TextEditingController(
    text: Platform.isAndroid ? 'http://10.0.2.2:18080' : 'http://127.0.0.1:18080',
  );
  int? personId;
  int? editingId;
  String page = 'weight';
  String error = '';
  List<dynamic> weights = [];
  List<dynamic> foods = [];

  @override
  void dispose() {
    name.dispose();
    day.dispose();
    value.dispose();
    address.dispose();
    super.dispose();
  }

  Future<dynamic> request(
    String path, {
    String method = 'GET',
    Object? data,
  }) async {
    final client = HttpClient();
    try {
      final uri = Uri.parse('${address.text}/backend$path');
      final req = await client.openUrl(method, uri);
      if (data != null) {
        req.headers.contentType = ContentType.json;
        req.write(jsonEncode(data));
      }
      final response = await req.close();
      final body = await response.transform(utf8.decoder).join();
      if (response.statusCode >= 400) throw Exception('입력 내용과 서버 상태를 확인하세요.');
      return body.isEmpty ? null : jsonDecode(body);
    } finally {
      client.close();
    }
  }

  Future<void> loadRecords() async {
    final weightList = await request('/weight?person_id=$personId');
    final foodList = await request('/food?person_id=$personId');
    if (!mounted) return;
    setState(() {
      weights = weightList;
      foods = foodList;
    });
  }

  Future<void> runAction(Future<void> Function() action) async {
    setState(() => error = '');
    try {
      await action();
    } catch (e) {
      if (mounted) setState(() => error = '요청 실패: $e');
    }
  }

  Future<void> saveName() => runAction(() async {
    final person = await request(
      '/person',
      method: 'POST',
      data: {'name': name.text},
    );
    if (!mounted) return;
    setState(() => personId = person['id']);
    await loadRecords();
  });

  Future<void> saveRecord() => runAction(() async {
    final data = <String, dynamic>{
      'person_id': personId,
      'recorded_on': day.text,
    };
    if (page == 'weight') {
      data['kg'] = double.tryParse(value.text);
    } else {
      data['description'] = value.text;
    }
    await request(
      '/$page${editingId == null ? '' : '/$editingId'}',
      method: editingId == null ? 'POST' : 'PUT',
      data: data,
    );
    editingId = null;
    value.clear();
    await loadRecords();
  });

  Future<void> deleteRecord(int id) => runAction(() async {
    await request('/$page/$id', method: 'DELETE');
    editingId = null;
    value.clear();
    await loadRecords();
  });

  @override
  Widget build(BuildContext context) {
    final records = page == 'weight' ? weights : foods;
    return Scaffold(
      appBar: AppBar(title: const Text('healthy-day')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          const Text('로컬 실습용입니다. 이름은 로그인이 아닙니다.'),
          if (error.isNotEmpty) Text(error),
          if (personId == null) ...[
            TextField(
              controller: address,
              decoration: const InputDecoration(labelText: 'API 주소'),
            ),
            TextField(
              controller: name,
              decoration: const InputDecoration(labelText: '이름'),
            ),
            ElevatedButton(onPressed: saveName, child: const Text('시작')),
          ] else ...[
            Text('${name.text} 님의 기록'),
            TextButton(
              onPressed: () => setState(() {
                personId = null;
                editingId = null;
              }),
              child: const Text('이름 변경'),
            ),
            Row(
              children: [
                TextButton(
                  onPressed: () => setState(() {
                    page = 'weight';
                    editingId = null;
                    value.clear();
                  }),
                  child: const Text('몸무게'),
                ),
                TextButton(
                  onPressed: () => setState(() {
                    page = 'food';
                    editingId = null;
                    value.clear();
                  }),
                  child: const Text('음식'),
                ),
              ],
            ),
            TextField(
              controller: day,
              decoration: const InputDecoration(labelText: '날짜 (YYYY-MM-DD)'),
            ),
            TextField(
              controller: value,
              decoration: InputDecoration(
                labelText: page == 'weight' ? '몸무게 (kg)' : '음식',
              ),
              keyboardType: page == 'weight'
                  ? TextInputType.number
                  : TextInputType.text,
            ),
            ElevatedButton(
              onPressed: saveRecord,
              child: Text(editingId == null ? '등록' : '수정 저장'),
            ),
            if (editingId != null)
              TextButton(
                onPressed: () => setState(() {
                  editingId = null;
                  value.clear();
                }),
                child: const Text('취소'),
              ),
            ...records.map(
              (record) => ListTile(
                title: Text(
                  '${record['recorded_on']} — ${page == 'weight' ? '${record['kg']} kg' : record['description']}',
                ),
                trailing: Wrap(
                  children: [
                    TextButton(
                      onPressed: () => setState(() {
                        editingId = record['id'];
                        day.text = record['recorded_on'];
                        value.text = page == 'weight'
                            ? '${record['kg']}'
                            : record['description'];
                      }),
                      child: const Text('수정'),
                    ),
                    TextButton(
                      onPressed: () => deleteRecord(record['id']),
                      child: const Text('삭제'),
                    ),
                  ],
                ),
              ),
            ),
            if (page == 'weight' && weights.isNotEmpty) ...[
              const Text('몸무게 변화 (입력 순서는 날짜순)'),
              const SizedBox(height: 20),
              SizedBox(
                height: 220,
                child: LineChart(
                  LineChartData(
                    lineBarsData: [
                      LineChartBarData(
                        spots: [
                          for (var i = 0; i < weights.length; i++)
                            FlSpot(
                              i.toDouble(),
                              (weights[i]['kg'] as num).toDouble(),
                            ),
                        ],
                      ),
                    ],
                    titlesData: const FlTitlesData(
                      bottomTitles: AxisTitles(),
                      topTitles: AxisTitles(),
                      rightTitles: AxisTitles(),
                    ),
                  ),
                ),
              ),
            ],
          ],
        ],
      ),
    );
  }
}
