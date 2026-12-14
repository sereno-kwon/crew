/** tools/build.py 가 data/programs/*.json 으로 만드는 가격표입니다. 직접 고치지 말고 JSON 을 고친 뒤 빌드해서 Apps Script 에 다시 붙여 넣으세요. */
var PROGRAMS = {
  "yohemite": {
    "title": "요헤미티 크루 공동구매",
    "code": "YH",
    "mins": "카페인110·에너지젤·쉐이크 30팩 이상, 워터 50통 이상",
    "products": [
      {
        "slug": "gel-caf",
        "ko": "요헤미티 에너지젤 카페인110",
        "unit": "팩",
        "tiers": [
          [
            30,
            16500,
            48
          ],
          [
            60,
            16300,
            49
          ],
          [
            90,
            16000,
            50
          ]
        ]
      },
      {
        "slug": "gel",
        "ko": "요헤미티 에너지젤",
        "unit": "팩",
        "tiers": [
          [
            30,
            15500,
            48
          ],
          [
            60,
            15300,
            49
          ],
          [
            90,
            15000,
            50
          ]
        ]
      },
      {
        "slug": "protein",
        "ko": "요헤미티 단백질 쉐이크 데일리",
        "unit": "팩",
        "tiers": [
          [
            30,
            21900,
            45
          ],
          [
            60,
            21500,
            46
          ],
          [
            90,
            21000,
            47
          ]
        ]
      },
      {
        "slug": "water",
        "ko": "요헤미티 워터",
        "unit": "통",
        "tiers": [
          [
            50,
            6900,
            42
          ],
          [
            100,
            6600,
            45
          ],
          [
            200,
            6200,
            48
          ]
        ]
      }
    ],
    "skus": {
      "gel-caf": {
        "product": "gel-caf",
        "name": "요헤미티 에너지젤 카페인110"
      },
      "gel": {
        "product": "gel",
        "name": "요헤미티 에너지젤"
      },
      "protein-고소한 곡물맛": {
        "product": "protein",
        "name": "요헤미티 단백질 쉐이크 데일리 고소한 곡물맛"
      },
      "protein-카카오 크런치맛": {
        "product": "protein",
        "name": "요헤미티 단백질 쉐이크 데일리 카카오 크런치맛"
      },
      "water-오리지널": {
        "product": "water",
        "name": "요헤미티 워터 오리지널"
      },
      "water-레몬": {
        "product": "water",
        "name": "요헤미티 워터 레몬"
      },
      "water-피치": {
        "product": "water",
        "name": "요헤미티 워터 피치"
      },
      "water-청포도": {
        "product": "water",
        "name": "요헤미티 워터 청포도"
      }
    }
  }
};
