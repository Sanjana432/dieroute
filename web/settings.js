export default {
  "controls": [
    {
      "name": "scenario",
      "label": "Netlist",
      "value": "trunk",
      "options": [
        [
          "trunk",
          "Shared channel"
        ],
        [
          "cross",
          "Crossing routes"
        ]
      ]
    },
    {
      "name": "capacity",
      "label": "Tracks per edge",
      "value": 2,
      "min": 1,
      "max": 4
    },
    {
      "name": "penalty",
      "label": "Overflow cost",
      "value": 12,
      "min": 1,
      "max": 25
    }
  ],
  "view": "split",
  "chart": "heat",
  "download": "routing-comparison"
};
