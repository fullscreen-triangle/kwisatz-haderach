"""Products page 06 figures: kage, reading a recording's physical traces as intervals.

The numbers under KAGE and ALIGN are kage's published validation results (synthetic clips with
fixed seeds), as its manuscript reports them and its explainer page publishes them. The flicker
spectrum and the homography experiment are the book's own re-computations from kage's stated
recipes (Welch windows, guard bands; normalised DLT and the spectrum of the homography); the
setting-disc geometry evaluates kage's stated formula. Standard library only.

1. 06-shots.csv        change score of the four-shot clip, frame by frame
2. 06-halves.csv       sensor noise on the two halves of a frame: one row per compared bin
3. 06-noise.csv        noise read against noise added, and after x264 compression
4. 06-alias.csv        where flicker lands in the frame means, for every frame rate from 10 to 120 fps
   06-spectrum.csv     Welch spectrum of the frame means of a synthetic 30 fps clip lit from 50 Hz
5. 06-homography.csv   the angle the sky turned, from the homography of noisy star positions
6. 06-sky.csv          angle turned against time (real time and 30 times), and playback factor
                       intervals from a star field, a sun disc and sixteen cameras
7. 06-setting.csv      path angle of a setting disc against latitude, and the latitude readings
8. 06-align.csv        three recordings of one event: offset errors, cycle sums, distance differences
"""
import cmath
import csv
import math
import random
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


# kage validation results (synthetic clips, fixed seeds), as published.
KAGE = {'jumps': [0.0, 0.025, 0.017, 0.02, 0.018, 0.019, 0.021, 0.021, 0.014, 0.017, 0.015, 0.019, 0.018, 0.019, 0.022, 0.023, 0.013, 0.019, 0.011, 0.012, 0.015, 0.015, 0.01, 0.017, 0.021, 0.016, 0.022, 0.016, 0.026, 0.017, 0.023, 0.022, 0.02, 0.021, 0.018, 0.016, 0.016, 0.014, 0.019, 0.011, 0.025, 0.016, 0.012, 0.019, 0.023, 0.014, 0.015, 0.017, 0.02, 0.026, 0.028, 0.023, 0.024, 0.018, 0.017, 0.013, 0.012, 0.015, 0.023, 0.016, 0.023, 0.018, 1.0, 0.026, 0.037, 0.028, 0.024, 0.03, 0.031, 0.024, 0.036, 0.037, 0.028, 0.024, 0.033, 0.031, 0.039, 0.022, 0.029, 0.036, 0.037, 0.026, 0.029, 0.033, 0.023, 0.026, 0.037, 0.036, 0.027, 0.042, 0.038, 0.045, 0.026, 1.0, 0.016, 0.016, 1.0, 0.034, 0.034, 0.02, 0.031, 0.026, 0.027, 0.029, 0.035, 0.034, 0.037, 0.031, 0.034, 0.027, 0.024, 0.034, 0.037, 0.035, 0.04, 0.028, 0.031, 0.026, 0.024, 0.03, 0.039, 0.027, 0.028, 0.035, 0.958, 0.016, 0.025, 0.023, 0.028, 0.03, 0.02, 0.026, 0.025, 0.028, 0.022, 0.02, 0.019, 0.023, 0.023, 0.029, 0.019, 0.024, 0.023, 0.024, 0.026, 0.019, 0.025, 0.022, 0.03, 0.025, 0.018, 0.027, 0.016, 0.027, 0.019, 0.018, 0.02, 0.029, 0.046, 0.03, 0.023, 0.02, 0.02, 0.027, 0.025, 0.013, 0.027, 0.02, 0.031, 0.02, 0.023, 0.027, 0.03, 0.023, 0.034, 0.021, 0.024, 0.022, 0.019, 0.023, 0.02, 0.022, 0.017, 0.032, 0.025, 0.021, 1.0, 0.009, 0.017, 0.008, 0.007, 0.01, 0.013, 0.012, 0.006, 0.005, 0.01, 0.003, 0.008, 0.016, 0.016, 0.016, 0.017, 0.012, 0.009, 0.005, 0.005, 0.014, 0.009, 0.002, 0.005, 0.002, 0.003, 0.014, 0.021, 0.02, 0.009, 0.01, 0.014, 0.007, 0.006, 0.004, 0.011, 0.007, 0.007, 0.016, 0.009, 0.013, 0.01, 0.005, 0.017, 0.01, 0.006, 0.004, 0.012, 0.018, 0.011, 0.016, 0.007, 0.003, 0.024, 0.011, 0.007, 0.007, 0.006, 0.011, 0.004, 0.007], 'halves': [[2.0, 2.0, 'present', 19, 0], [2.0, 4.0, 'incoherent', 19, 19], [2.0, 6.0, 'incoherent', 19, 19], [2.0, 8.0, 'incoherent', 19, 19], [2.0, 10.0, 'incoherent', 19, 19], [2.0, 12.0, 'incoherent', 19, 19], [4.0, 2.0, 'incoherent', 19, 19], [4.0, 4.0, 'present', 19, 0], [4.0, 6.0, 'incoherent', 19, 19], [4.0, 8.0, 'incoherent', 19, 19], [4.0, 10.0, 'incoherent', 19, 19], [4.0, 12.0, 'incoherent', 19, 19], [6.0, 2.0, 'incoherent', 19, 19], [6.0, 4.0, 'incoherent', 19, 19], [6.0, 6.0, 'present', 19, 0], [6.0, 8.0, 'present', 19, 0], [6.0, 10.0, 'incoherent', 19, 19], [6.0, 12.0, 'incoherent', 19, 19], [8.0, 2.0, 'incoherent', 19, 19], [8.0, 4.0, 'incoherent', 19, 19], [8.0, 6.0, 'incoherent', 19, 3], [8.0, 8.0, 'present', 19, 0], [8.0, 10.0, 'present', 19, 0], [8.0, 12.0, 'incoherent', 19, 19], [10.0, 2.0, 'incoherent', 19, 19], [10.0, 4.0, 'incoherent', 19, 19], [10.0, 6.0, 'incoherent', 19, 19], [10.0, 8.0, 'present', 19, 0], [10.0, 10.0, 'present', 20, 0], [10.0, 12.0, 'present', 20, 0], [12.0, 2.0, 'incoherent', 19, 19], [12.0, 4.0, 'incoherent', 19, 19], [12.0, 6.0, 'incoherent', 19, 19], [12.0, 8.0, 'incoherent', 19, 19], [12.0, 10.0, 'present', 20, 0], [12.0, 12.0, 'present', 20, 0]], 'crf': [[0, 'present', 4.604, 4.853], [6, 'present', 4.585, 4.815], [12, 'present', 4.59, 4.858], [16, 'present', 4.548, 4.799], [18, 'present', 4.496, 4.744], [20, 'present', 4.24, 4.535], [23, 'present', 1.952, 2.329], [26, 'absent', 0.197, 0.234], [28, 'absent', 0.0, 0.066], [33, 'absent', 0.0, 0.0], [38, 'absent', 0.0, 0.0], [45, 'absent', 0.0, 0.059]], 'noise_level': [[1.0, 0.807, 0.844], [2.0, 1.558, 1.633], [3.0, 2.307, 2.437], [4.0, 3.069, 3.243], [6.0, 4.575, 4.87], [8.0, 6.072, 6.531], [12.0, 9.177, 9.829], [16.0, 12.165, 13.058]], 'rate': {'stars': [[1.0, 0.973, 1.02, 'present'], [3.0, 2.932, 3.067, 'present'], [10.0, 9.788, 10.223, 'present'], [30.0, 29.365, 30.669, 'present'], [100.0, 97.948, 102.071, 'present']], 'disc': [[1.0, 0.902, 1.336, 'present'], [3.0, 2.707, 4.007, 'present'], [10.0, 9.022, 13.358, 'present'], [30.0, 27.066, 40.073, 'present'], [100.0, 90.054, 133.325, 'present']]}, 'cal': [[350.0, 0.0, 'present', 19.583, 20.455], [350.0, 15.0, 'present', 19.53, 20.388], [350.0, 30.0, 'present', 19.545, 20.406], [350.0, 60.0, 'present', 19.578, 20.435], [700.0, 0.0, 'present', 19.586, 20.434], [700.0, 15.0, 'present', 19.566, 20.433], [700.0, 30.0, 'present', 19.55, 20.446], [700.0, 60.0, 'present', 19.469, 20.406], [1400.0, 0.0, 'present', 19.57, 20.436], [1400.0, 15.0, 'present', 19.594, 20.55], [1400.0, 30.0, 'present', 19.532, 20.486], [1400.0, 60.0, 'present', 19.485, 20.571], [2800.0, 0.0, 'present', 19.594, 20.448], [2800.0, 15.0, 'present', 19.554, 20.557], [2800.0, 30.0, 'present', 19.025, 20.166], [2800.0, 60.0, 'present', 19.267, 20.641]], 'setting': [[0.0, 0.0, 90.0, 90.0, 80.14, 90.0, 0.0, 9.86, 'present'], [15.0, 0.0, 75.0, 72.5, 72.79, 78.4, 10.17, 17.21, 'present'], [30.0, 0.0, 60.0, 55.81, 57.06, 63.86, 22.76, 32.94, 'present'], [45.0, 0.0, 45.0, 40.36, 41.74, 49.25, 34.97, 48.26, 'present'], [60.0, 0.0, 30.0, 26.14, 27.15, 33.65, 46.96, 62.85, 'present'], [0.0, 20.0, 90.0, 90.0, 80.14, 90.0, 0.0, 9.86, 'present'], [15.0, 20.0, 74.01, 71.37, 72.48, 78.03, 10.49, 17.52, 'present'], [30.0, 20.0, 57.85, 53.52, 54.85, 61.86, 24.46, 35.15, 'present'], [45.0, 20.0, 41.19, 36.65, 37.89, 45.41, 38.05, 52.11, 'present'], [60.0, 20.0, 22.84, 19.7, 20.37, 26.12, 52.03, 69.63, 'present']], 'angle': {'1.0': [[0.0, 0.0], [1.0, 0.0], [2.0, 0.0], [3.0, 0.01333], [4.0, 0.01839], [5.0, 0.02732], [6.0, 0.03128], [7.0, 0.03511], [8.0, 0.03808], [9.0, 0.04021], [10.0, 0.04514], [11.0, 0.04767], [12.0, 0.05405], [13.0, 0.06028], [14.0, 0.06406], [15.0, 0.06751], [16.0, 0.07035], [17.0, 0.07604], [18.0, 0.07859], [19.0, 0.08221], [20.0, 0.08993], [21.0, 0.09546], [22.0, 0.09709], [23.0, 0.09674], [24.0, 0.10174], [25.0, 0.10784], [26.0, 0.11064], [27.0, 0.12077], [28.0, 0.11865], [29.0, 0.12544], [30.0, 0.12863], [31.0, 0.12466], [32.0, 0.1347], [33.0, 0.13746], [34.0, 0.1357], [35.0, 0.14808], [36.0, 0.15512], [37.0, 0.1591], [38.0, 0.17033], [39.0, 0.17269], [40.0, 0.18347], [41.0, 0.18816], [42.0, 0.19021], [43.0, 0.1933], [44.0, 0.19766], [45.0, 0.20003], [46.0, 0.20246], [47.0, 0.20419], [48.0, 0.21247], [49.0, 0.2199], [50.0, 0.21787], [51.0, 0.22231], [52.0, 0.22694], [53.0, 0.23654], [54.0, 0.24188], [55.0, 0.24698], [56.0, 0.24786], [57.0, 0.24913], [58.0, 0.25432], [59.0, 0.26051], [60.0, 0.26554], [61.0, 0.26884], [62.0, 0.26732], [63.0, 0.2764], [64.0, 0.27507], [65.0, 0.28448], [66.0, 0.28766], [67.0, 0.28968], [68.0, 0.29856], [69.0, 0.3006], [70.0, 0.30066], [71.0, 0.30749], [72.0, 0.31658], [73.0, 0.32004], [74.0, 0.3198], [75.0, 0.32526], [76.0, 0.32784], [77.0, 0.33067], [78.0, 0.33145], [79.0, 0.33399], [80.0, 0.34766], [81.0, 0.35039], [82.0, 0.35334], [83.0, 0.35624], [84.0, 0.36086], [85.0, 0.36321], [86.0, 0.36357], [87.0, 0.37268], [88.0, 0.3763], [89.0, 0.38069], [90.0, 0.39075], [91.0, 0.38374], [92.0, 0.39048], [93.0, 0.3965], [94.0, 0.39798], [95.0, 0.4054], [96.0, 0.41189], [97.0, 0.41777], [98.0, 0.41971], [99.0, 0.42294], [100.0, 0.43032], [101.0, 0.43271], [102.0, 0.43564], [103.0, 0.43879], [104.0, 0.44402], [105.0, 0.44503], [106.0, 0.4476], [107.0, 0.45013], [108.0, 0.4586], [109.0, 0.46066], [110.0, 0.46584], [111.0, 0.47272], [112.0, 0.46934], [113.0, 0.47555], [114.0, 0.4764], [115.0, 0.48092], [116.0, 0.49163], [117.0, 0.49009], [118.0, 0.49722], [119.0, 0.48973], [120.0, 0.50063], [121.0, 0.51266], [122.0, 0.51411], [123.0, 0.51963], [124.0, 0.52879], [125.0, 0.53028], [126.0, 0.53352], [127.0, 0.5451], [128.0, 0.54181], [129.0, 0.54735], [130.0, 0.54803], [131.0, 0.54919], [132.0, 0.55742], [133.0, 0.5601], [134.0, 0.56278], [135.0, 0.5692], [136.0, 0.57253], [137.0, 0.57658], [138.0, 0.58278], [139.0, 0.58468], [140.0, 0.5875], [141.0, 0.58839], [142.0, 0.59172], [143.0, 0.59432], [144.0, 0.60794], [145.0, 0.60885], [146.0, 0.61055], [147.0, 0.61509], [148.0, 0.61638], [149.0, 0.61929], [150.0, 0.62481], [151.0, 0.63825], [152.0, 0.6428], [153.0, 0.64657], [154.0, 0.65416], [155.0, 0.656], [156.0, 0.66107], [157.0, 0.66512], [158.0, 0.67191], [159.0, 0.67909], [160.0, 0.67864], [161.0, 0.68894], [162.0, 0.69004], [163.0, 0.69716], [164.0, 0.70191], [165.0, 0.70157], [166.0, 0.70626], [167.0, 0.70922], [168.0, 0.71151], [169.0, 0.71024], [170.0, 0.71623], [171.0, 0.71539], [172.0, 0.72138], [173.0, 0.72971], [174.0, 0.72906], [175.0, 0.73784], [176.0, 0.74414], [177.0, 0.74181], [178.0, 0.74423], [179.0, 0.74758], [180.0, 0.75469], [181.0, 0.75628], [182.0, 0.75937], [183.0, 0.76517], [184.0, 0.76694], [185.0, 0.76834], [186.0, 0.77084], [187.0, 0.7785], [188.0, 0.78899], [189.0, 0.78673], [190.0, 0.79242], [191.0, 0.80168], [192.0, 0.80878], [193.0, 0.81039], [194.0, 0.81399], [195.0, 0.81749], [196.0, 0.82027], [197.0, 0.82405], [198.0, 0.82832], [199.0, 0.83263], [200.0, 0.83483], [201.0, 0.84526], [202.0, 0.84806], [203.0, 0.84935], [204.0, 0.85368], [205.0, 0.85567], [206.0, 0.86293], [207.0, 0.87158], [208.0, 0.87108], [209.0, 0.88202], [210.0, 0.88274], [211.0, 0.89502], [212.0, 0.89587], [213.0, 0.89632], [214.0, 0.90383], [215.0, 0.90795], [216.0, 0.90957], [217.0, 0.91136], [218.0, 0.92329], [219.0, 0.92276], [220.0, 0.92985], [221.0, 0.93206], [222.0, 0.93128], [223.0, 0.93556], [224.0, 0.94149], [225.0, 0.9459], [226.0, 0.94458], [227.0, 0.94869], [228.0, 0.95622], [229.0, 0.95903], [230.0, 0.96913], [231.0, 0.96775], [232.0, 0.97267], [233.0, 0.97777], [234.0, 0.97714], [235.0, 0.981], [236.0, 0.9835], [237.0, 0.99268], [238.0, 0.99503], [239.0, 1.00609]], '30.0': [[0.0, 0.0], [0.083, 0.00543], [0.167, 0.02851], [0.25, 0.03168], [0.333, 0.04245], [0.417, 0.05597], [0.5, 0.06414], [0.583, 0.0792], [0.667, 0.09079], [0.75, 0.09605], [0.833, 0.10908], [0.917, 0.12101], [1.0, 0.12476], [1.083, 0.1368], [1.167, 0.1476], [1.25, 0.16671], [1.333, 0.17913], [1.417, 0.19033], [1.5, 0.20435], [1.583, 0.21234], [1.667, 0.22282], [1.75, 0.23404], [1.833, 0.24655], [1.917, 0.25066], [2.0, 0.26642], [2.083, 0.27183], [2.167, 0.27751], [2.25, 0.29465], [2.333, 0.30472], [2.417, 0.31882], [2.5, 0.32487], [2.583, 0.33271], [2.667, 0.33938], [2.75, 0.35761], [2.833, 0.36313], [2.917, 0.37448], [3.0, 0.38673], [3.083, 0.39085], [3.167, 0.40049], [3.25, 0.41474], [3.333, 0.43078], [3.417, 0.43974], [3.5, 0.4434], [3.583, 0.45658], [3.667, 0.46502], [3.75, 0.47403], [3.833, 0.48414], [3.917, 0.49526], [4.0, 0.49934], [4.083, 0.52232], [4.167, 0.53137], [4.25, 0.5429], [4.333, 0.54822], [4.417, 0.55821], [4.5, 0.56931], [4.583, 0.57633], [4.667, 0.58225], [4.75, 0.59494], [4.833, 0.61034], [4.917, 0.61608], [5.0, 0.62099], [5.083, 0.64012], [5.167, 0.65696], [5.25, 0.67073], [5.333, 0.68216], [5.417, 0.69362], [5.5, 0.70192], [5.583, 0.70807], [5.667, 0.71309], [5.75, 0.72208], [5.833, 0.73523], [5.917, 0.74838], [6.0, 0.75087], [6.083, 0.76293], [6.167, 0.77059], [6.25, 0.78414], [6.333, 0.78956], [6.417, 0.81006], [6.5, 0.81672], [6.583, 0.82761], [6.667, 0.83993], [6.75, 0.84878], [6.833, 0.86004], [6.917, 0.86572], [7.0, 0.88313], [7.083, 0.89641], [7.167, 0.90712], [7.25, 0.91177], [7.333, 0.92638], [7.417, 0.93164], [7.5, 0.94465], [7.583, 0.95886], [7.667, 0.96529], [7.75, 0.97354], [7.833, 0.97798], [7.917, 0.99429], [8.0, 1.01192], [8.083, 1.02005], [8.167, 1.02607], [8.25, 1.04768], [8.333, 1.05672], [8.417, 1.06545], [8.5, 1.07138], [8.583, 1.089], [8.667, 1.09225], [8.75, 1.10286], [8.833, 1.1137], [8.917, 1.11774], [9.0, 1.1212], [9.083, 1.14417], [9.167, 1.15585], [9.25, 1.16771], [9.333, 1.17646], [9.417, 1.18687], [9.5, 1.19288], [9.583, 1.21074], [9.667, 1.22001], [9.75, 1.22624], [9.833, 1.24023], [9.917, 1.25271], [10.0, 1.26314], [10.083, 1.27102], [10.167, 1.28347], [10.25, 1.30151], [10.333, 1.30699], [10.417, 1.32568], [10.5, 1.31586], [10.583, 1.32984], [10.667, 1.33923], [10.75, 1.34406], [10.833, 1.3612], [10.917, 1.36718], [11.0, 1.3829], [11.083, 1.38956], [11.167, 1.40346], [11.25, 1.4146], [11.333, 1.42332], [11.417, 1.45343], [11.5, 1.45836], [11.583, 1.46573], [11.667, 1.46701], [11.75, 1.48651], [11.833, 1.49721], [11.917, 1.50289], [12.0, 1.50842], [12.083, 1.51009], [12.167, 1.51267], [12.25, 1.53636], [12.333, 1.5425], [12.417, 1.56265], [12.5, 1.57394], [12.583, 1.58282], [12.667, 1.59614], [12.75, 1.61235], [12.833, 1.6216], [12.917, 1.62814], [13.0, 1.63459], [13.083, 1.64037], [13.167, 1.64894], [13.25, 1.65192], [13.333, 1.68641], [13.417, 1.69391], [13.5, 1.708], [13.583, 1.70858], [13.667, 1.72841], [13.75, 1.73156], [13.833, 1.73727], [13.917, 1.75407], [14.0, 1.75494], [14.083, 1.76409], [14.167, 1.77059], [14.25, 1.77873], [14.333, 1.79751], [14.417, 1.80855], [14.5, 1.82617], [14.583, 1.84829], [14.667, 1.85167], [14.75, 1.85896], [14.833, 1.86615], [14.917, 1.87589], [15.0, 1.88299], [15.083, 1.89737], [15.167, 1.89901], [15.25, 1.91223], [15.333, 1.91159], [15.417, 1.93843], [15.5, 1.95565], [15.583, 1.96567], [15.667, 1.98042], [15.75, 1.98672], [15.833, 1.99064], [15.917, 2.00167], [16.0, 2.01207], [16.083, 2.01547], [16.167, 2.02998], [16.25, 2.04457], [16.333, 2.04942], [16.417, 2.06514], [16.5, 2.0937], [16.583, 2.10443], [16.667, 2.10408], [16.75, 2.10938], [16.833, 2.11608], [16.917, 2.12128], [17.0, 2.13188], [17.083, 2.14232], [17.167, 2.14609], [17.25, 2.15433], [17.333, 2.16982], [17.417, 2.18565], [17.5, 2.19843], [17.583, 2.23321], [17.667, 2.22822], [17.75, 2.23803], [17.833, 2.24348], [17.917, 2.24968], [18.0, 2.25292], [18.083, 2.27136], [18.167, 2.28015], [18.25, 2.29177], [18.333, 2.30476], [18.417, 2.32089], [18.5, 2.32943], [18.583, 2.34157], [18.667, 2.35863], [18.75, 2.36616], [18.833, 2.36928], [18.917, 2.37792], [19.0, 2.39339], [19.083, 2.3956], [19.167, 2.41159], [19.25, 2.42324], [19.333, 2.42982], [19.417, 2.44344], [19.5, 2.4555], [19.583, 2.46055], [19.667, 2.47302], [19.75, 2.48685], [19.833, 2.49662], [19.917, 2.50022]]}, 'depth': [[0.0, 'no_signal', None], [0.0005, 'reading', [338.9391052468135, 338.9391052468135]], [0.001, 'reading', [1303.117401973228, 1303.117401973228]], [0.002, 'reading', [5449.859584170994, 5449.859584170994]], [0.004, 'reading', [20651.711050217666, 20651.711050217666]], [0.008, 'reading', [76778.71941557243, 76778.71941557243]], [0.016, 'reading', [345308.11794299295, 345308.11794299295]], [0.03, 'reading', [1240120.1803241626, 1240120.1803241626]]]}

# Several recordings of one event (kage validation, as the explainer page publishes it):
# offset errors (channel, error ms, interval half-width ms), cycle sums (cut?, channel, sum s,
# closes?) and distance differences (true m, interval low, high).
ALIGN_ERR = [("video", 2.98, 50), ("audio", 0.14, 10), ("video", 16.04, 50), ("audio", 0.35, 10), ("video", 14.72, 50),
             ("audio", -0.12, 10), ("video", -12.44, 50), ("audio", 2.08, 10), ("video", -1.12, 50), ("audio", 1.79, 10),
             ("video", 11.32, 50), ("audio", -0.63, 10), ("video", -16.98, 50), ("audio", 0.71, 10), ("video", 1.54, 50),
             ("audio", 0.34, 10), ("video", 18.06, 50), ("audio", -0.38, 10), ("video", 15.65, 50), ("audio", -1.5, 10),
             ("video", 12.23, 50), ("audio", -1.87, 10), ("video", -3.59, 50), ("audio", 0.2, 10), ("video", -0.59, 50),
             ("audio", -1.45, 10), ("video", 14.24, 50), ("audio", 1.28, 10), ("video", 14.97, 50), ("audio", 1.92, 10),
             ("video", -13.87, 50), ("audio", -0.26, 10), ("video", 10.05, 50), ("audio", 0.28, 10), ("video", -12.24, 50),
             ("audio", -1.25, 10), ("video", 13.13, 50), ("audio", 1.53, 10), ("video", -18.89, 50), ("audio", 1.7, 10),
             ("video", 3.79, 50), ("audio", 0.82, 10), ("video", -9.06, 50), ("audio", 1.75, 10), ("video", 10.81, 50),
             ("audio", -0.49, 10), ("video", -16.74, 50), ("audio", 0.51, 10)]
CYCLES = [(False, "video", 0.002, True), (False, "audio", -0.0, True), (False, "video", 0.0, True), (False, "audio", -0.0, True),
          (False, "video", -0.0, True), (False, "audio", -0.0, True), (False, "video", -0.0, True), (False, "audio", 0.001, True),
          (False, "video", 0.0, True), (False, "audio", -0.001, True), (False, "video", -0.036, True), (False, "audio", -0.002, True),
          (False, "video", 0.036, True), (False, "audio", 0.001, True), (False, "video", -0.037, True), (False, "audio", 0.003, True),
          (True, "video", 0.002, True), (True, "audio", -0.0, True), (True, "audio", -0.001, True), (True, "video", -2.037, False),
          (True, "audio", 0.0, True)]
DIST = [(74.46, 51.97, 99.65), (44.28, 27.56, 72.9), (-30.17, -47.4, -4.27), (-23.76, -51.18, -7.73), (26.52, 4.68, 47.85),
        (50.27, 32.02, 77.79), (31.01, 4.13, 47.25), (13.33, -7.1, 35.62), (-17.68, -33.14, 9.58), (-0.21, -15.47, 27.25),
        (-60.53, -79.16, -33.27), (-60.32, -85.32, -38.89), (19.97, -0.33, 42.39), (50.28, 32.35, 78.16), (30.31, 13.46, 57.46),
        (-8.82, -35.36, 7.36), (-24.06, -42.85, -0.12), (-15.23, -41.08, 1.64), (40.01, 22.19, 67.02), (-26.04, -55.72, -11.86),
        (-66.05, -88.86, -42.12), (-19.49, -45.44, -2.48), (-52.66, -71.99, -26.73), (-33.17, -61.93, -17.54)]

TERMS = {"present": "consistent", "incoherent": "inconsistent", "absent": "absent", "open": "undetermined"}

# 1. Shots ------------------------------------------------------------------------------
FPS = 25.0
CUTS = {62, 124, 186}
FLASH = (93, 96)  # the flash at 3.72 s: the score jumps at its onset and again at its end
rows = []
for i, j in enumerate(KAGE["jumps"]):
    if i in CUTS:
        event = "cut read"
    elif FLASH[0] <= i <= FLASH[1] and j >= 0.3:
        event = "flash, not cut"
    else:
        event = "steady"
    shot = sum(1 for c in CUTS if i >= c) + 1
    rows.append([round(i / FPS, 3), j, event, f"shot {shot}"])
write("06-shots.csv", ["time_s", "change_score", "event", "shot"], rows)

# 2. Halves: one row per compared intensity bin ------------------------------------------
rows = []
for left, right, reading, compared, differ in KAGE["halves"]:
    for k in range(compared):
        rows.append([f"σ = {left:g}", f"σ = {right:g}", round(max(left, right) / min(left, right), 3),
                     TERMS[reading], "differs" if k < differ else "agrees"])
write("06-halves.csv", ["left_half", "right_half", "ratio", "reading", "bin"], rows)

# 3. Noise level and compression ---------------------------------------------------------
rows = []
for sigma, lo, hi in KAGE["noise_level"]:
    rows.append(["noise added", f"σ added = {sigma:g}", sigma, lo, hi, "level read", round((lo + hi) / 2 / sigma, 3)])
for crf, reading, lo, hi in KAGE["crf"]:
    rows.append(["x264 at CRF, σ = 6", f"CRF {crf}", crf, lo, hi, "level read" if reading == "present" else "absent", ""])
write("06-noise.csv", ["experiment", "condition", "setting", "low", "high", "reading", "read_over_added"], rows)

# 4. Flicker: Welch spectrum of a synthetic clip (book's re-computation) -----------------
# kage's validation clip: 20 s, 30 fps, 160x120, pixel noise sigma 2, light 1 + m sin(2 pi 100 t)
# integrated over a 1/250 s exposure. The frame mean of 19,200 pixels carries noise 2/sqrt(19200).
R, T, E = 30.0, 20.0, 1 / 250
BASE = 120.0
N = int(R * T)
SIG_MEAN = 2.0 / math.sqrt(160 * 120)


def frame_means(m, seed):
    rng = random.Random(seed)
    out = []
    for n in range(N):
        t0 = n / R
        # exact integral of sin(2 pi F t) over [t0, t0 + E], divided by E
        F = 100.0
        integ = (math.cos(2 * math.pi * F * t0) - math.cos(2 * math.pi * F * (t0 + E))) / (2 * math.pi * F * E)
        out.append(BASE * (1 + m * integ) + rng.gauss(0, SIG_MEAN))
    return out


def welch(x, fs, seg):
    hop = seg // 2
    win = [0.5 - 0.5 * math.cos(2 * math.pi * k / (seg - 1)) for k in range(seg)]
    acc = [0.0] * (seg // 2 + 1)
    count = 0
    for start in range(0, len(x) - seg + 1, hop):
        s = x[start:start + seg]
        # linear detrend
        tm = (seg - 1) / 2
        xm = sum(s) / seg
        b = sum((k - tm) * (v - xm) for k, v in enumerate(s)) / sum((k - tm) ** 2 for k in range(seg))
        s = [v - xm - b * (k - tm) for k, v in enumerate(s)]
        for f in range(seg // 2 + 1):
            z = sum(s[k] * win[k] * cmath.exp(-2j * math.pi * f * k / seg) for k in range(seg))
            acc[f] += abs(z) ** 2
        count += 1
    return [(f * fs / seg, a / count) for f, a in enumerate(acc)], count


def alias(f, r):
    return abs(f - r * round(f / r))


rows = []
SEG = int(8 * R)
ratios = {}
for m, label in ((0.03, "3 %"), (0.01, "1 %"), (0.001, "0.1 %"), (0.0005, "0.05 %"), (0.0, "no flicker")):
    spec, windows = welch(frame_means(m, 7), R, SEG)
    powers = sorted(p for _, p in spec)
    med = powers[len(powers) // 2]
    a50, a60 = alias(100, R), alias(120, R)
    for f, p in spec:
        if abs(f - a50) < 1e-9:
            where = "alias of the 50 Hz grid (10 Hz)"
        elif f <= 0.25 or f >= R / 2 - 0.25:
            where = "guard band (60 Hz grid aliases to 0 Hz)"
        else:
            where = "elsewhere"
        rows.append([label, round(f, 4), round(math.log10(max(p / med, 1e-12)), 4), where])
    peak = [p for f, p in spec if abs(f - a50) < 1e-9][0] / med
    ratios[label] = peak
    print("depth", label, "windows", windows, "power at 10 Hz over median", round(peak, 1))
write("06-spectrum.csv", ["depth", "frequency_hz", "log10_power_over_median", "where"], rows)
print("published:", [(d, o, (p[0] if p else None)) for d, o, p in KAGE["depth"]])

# 4b. The alias of mains flicker against frame rate (kage's equation) ---------------------
rows = []
for k in range(1000, 12001, 5):
    r = k / 100
    for flick, grid in ((100.0, "50 Hz grid (100 Hz flicker)"), (120.0, "60 Hz grid (120 Hz flicker)")):
        a = alias(flick, r)
        readable = "readable" if 0.25 < a < r / 2 - 0.25 else "unreadable (within 0.25 Hz of 0 or r/2)"
        rows.append([r, grid, round(a, 4), round(a / (r / 2), 4), readable])
write("06-alias.csv", ["frame_rate_fps", "grid", "alias_hz", "alias_over_nyquist", "readability"], rows)

# 5. The angle from the homography (book's re-computation) -------------------------------


def mul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def det(M):
    return (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1]) - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
            + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))


def inv(M):
    d = det(M)

    def c(i, j):
        r = [x for x in range(3) if x != i]
        k = [x for x in range(3) if x != j]
        return (-1) ** (i + j) * (M[r[0]][k[0]] * M[r[1]][k[1]] - M[r[0]][k[1]] * M[r[1]][k[0]])
    return [[c(j, i) / d for j in range(3)] for i in range(3)]


def rotation(u, th):
    x, y, z = u
    c, s = math.cos(th), math.sin(th)
    C = 1 - c
    return [[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
            [z * x * C - y * s, z * y * C + x * s, c + z * z * C]]


def solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(M[r][i]))
        M[i], M[p] = M[p], M[i]
        for r in range(n):
            if r != i:
                f = M[r][i] / M[i][i]
                for c in range(i, n + 1):
                    M[r][c] -= f * M[i][c]
    return [M[i][n] / M[i][i] for i in range(n)]


def normalise(pts):
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    d = sum(math.hypot(p[0] - cx, p[1] - cy) for p in pts) / len(pts)
    s = math.sqrt(2) / d
    return [((p[0] - cx) * s, (p[1] - cy) * s) for p in pts], [[s, 0, -s * cx], [0, s, -s * cy], [0, 0, 1]]


def dlt(P, Q):
    """Normalised direct linear transform, least squares with h33 = 1."""
    Pn, T1 = normalise(P)
    Qn, T2 = normalise(Q)
    A = [[0.0] * 8 for _ in range(8)]
    b = [0.0] * 8
    for (x, y), (u, v) in zip(Pn, Qn):
        for r, t in (([x, y, 1, 0, 0, 0, -u * x, -u * y], u), ([0, 0, 0, x, y, 1, -v * x, -v * y], v)):
            for i in range(8):
                b[i] += r[i] * t
                for j in range(8):
                    A[i][j] += r[i] * r[j]
    h = solve(A, b) + [1.0]
    return mul(mul(inv(T2), [h[0:3], h[3:6], h[6:9]]), T1)


def angle_minors(H):
    d = det(H)
    k = math.copysign(abs(d) ** (1 / 3), d)
    M = [[v / k for v in r] for r in H]
    E = [[M[i][j] - (1 if i == j else 0) for j in range(3)] for i in range(3)]
    s = (E[0][0] * E[1][1] - E[0][1] * E[1][0] + E[0][0] * E[2][2] - E[0][2] * E[2][0]
         + E[1][1] * E[2][2] - E[1][2] * E[2][1])
    minors = 2 * math.asin(min(1.0, math.sqrt(max(0.0, s)) / 2))
    trace = math.acos(max(-1.0, min(1.0, (M[0][0] + M[1][1] + M[2][2] - 1) / 2)))
    return minors, trace


rng = random.Random(2026)
rows = []
exact_err = 0.0
for noise in (0.1, 0.5, 1.5):
    for trial in range(300):
        th_deg = 10 ** rng.uniform(-2, 1)
        f = 10 ** rng.uniform(math.log10(350), math.log10(2800))
        tilt = rng.uniform(0, 80)
        az = rng.uniform(0, 2 * math.pi)
        u = [math.sin(math.radians(tilt)) * math.cos(az), math.sin(math.radians(tilt)) * math.sin(az),
             math.cos(math.radians(tilt))]
        K = [[f, 0.002 * f, 320 + rng.uniform(-120, 120)], [0, f * 1.01, 180 + rng.uniform(-80, 80)], [0, 0, 1]]
        H = mul(mul(K, rotation(u, math.radians(th_deg))), inv(K))
        Hs = [[v * 2.7 for v in r] for r in H]  # an arbitrary scale: the angle must not care
        exact_err = max(exact_err, abs(math.degrees(angle_minors(Hs)[0]) - th_deg))
        P, Q = [], []
        for _ in range(60):
            x = (rng.uniform(0, 640), rng.uniform(0, 360))
            q = [H[i][0] * x[0] + H[i][1] * x[1] + H[i][2] for i in range(3)]
            P.append((x[0] + rng.gauss(0, noise), x[1] + rng.gauss(0, noise)))
            Q.append((q[0] / q[2] + rng.gauss(0, noise), q[1] / q[2] + rng.gauss(0, noise)))
        mi, tr = angle_minors(dlt(P, Q))
        shift_px = math.radians(th_deg) * f  # how far the field moves, roughly, in pixels
        for method, got in (("sum of minors", mi), ("trace", tr)):
            rel = max(abs(math.degrees(got) - th_deg) / th_deg, 1e-6)
            rows.append([f"{noise:g} px", round(th_deg, 5), round(math.log10(th_deg), 4), round(f, 1), round(tilt, 1),
                         method, round(math.log10(rel), 4), round(math.log10(noise / shift_px), 4)])
print("largest error of the exact identity over all cameras:", exact_err, "deg")
write("06-homography.csv", ["pixel_noise", "theta_deg", "log10_theta_deg", "focal_px", "pole_off_axis_deg", "method",
                            "log10_relative_error", "log10_noise_over_shift"], rows)
for method in ("sum of minors", "trace"):
    errs = sorted(r[6] for r in rows if r[5] == method)
    print(method, "median log10 relative error", errs[len(errs) // 2])

# 6-7. The sky clock: angle against time, and playback factor intervals -----------------
SIDEREAL = 360 / 86164.0905  # degrees per second
rows = []
for key, label in (("1.0", "real time (p = 1)"), ("30.0", "time-lapse (p = 30)")):
    p = float(key)
    for t, a in KAGE["angle"][key]:
        rows.append(["angle", label, "angle read", t, a] + [""] * 8)
        rows.append(["angle", label, "sidereal rate × p", t, round(p * SIDEREAL * t, 5)] + [""] * 8)
for kind, label in (("stars", "star field"), ("disc", "sun disc")):
    for p, lo, hi, reading in KAGE["rate"][kind]:
        rows.append(["playback factor", label, "", "", "", f"{label}, p = {p:g}", p, round(lo / p, 4), round(hi / p, 4),
                     round(100 * (hi - lo) / p, 2), "", "", TERMS[reading]])
for focal, pole, reading, lo, hi in KAGE["cal"]:
    rows.append(["playback factor", "sixteen cameras, p = 20", "", "", "", f"f = {focal:g} px, pole {pole:g}° off axis", 20.0,
                 round(lo / 20, 4), round(hi / 20, 4), round(100 * (hi - lo) / 20, 2), f"{focal:g} px", f"{pole:g}°",
                 TERMS[reading]])
write("06-sky.csv", ["panel", "source", "series", "frame_time_s", "angle_deg", "case", "true_factor", "low_over_truth",
                     "high_over_truth", "width_pct", "focal", "pole_off_axis", "reading"], rows)

# 8. Setting disc: sin(alpha) = sqrt(cos^2 phi - sin^2 delta) / cos delta ----------------
rows = []
for dec in (0.0, 10.0, 20.0, 28.6):
    for i in range(0, 181):
        phi = i * 0.5
        c2 = math.cos(math.radians(phi)) ** 2 - math.sin(math.radians(dec)) ** 2
        if c2 <= 0:
            continue
        alpha = math.degrees(math.asin(math.sqrt(c2) / math.cos(math.radians(dec))))
        rows.append(["path angle (formula)", f"δ = {dec:g}°", "", phi, round(alpha, 3), "", ""])
for lat, dec, alpha, apparent, alo, ahi, llo, lhi, reading in KAGE["setting"]:
    rows.append(["reading (validation)", f"δ = {dec:g}°", f"φ = {lat:g}°, δ = {dec:g}°", lat, alpha, llo, lhi])
write("06-setting.csv", ["series", "declination", "case", "latitude_deg", "path_angle_deg", "latitude_low",
                         "latitude_high"], rows)

# 9. Several recordings of one event: offsets, cycles, distances ------------------------
rows = []
for k, (ch, err, hw) in enumerate(ALIGN_ERR):
    rows.append(["offset error", "picture" if ch == "video" else "sound", k // 2 + 1, err, hw, "", "", "", "", "",
                 "inside its interval" if abs(err) <= hw else "outside"])
for k, (cut, ch, sm, closes) in enumerate(CYCLES):
    rows.append(["cycle sum", "picture" if ch == "video" else "sound", k + 1, "", "", sm,
                 "2 s cut from one recording" if cut else "intact set", "", "", "",
                 "closes" if closes else "does not close"])
for k, (true, lo, hi) in enumerate(DIST):
    rows.append(["distance difference", "picture − sound", k + 1, "", "", "", "", true, lo, hi,
                 "contains the truth" if lo <= true <= hi else "misses"])
write("06-align.csv", ["panel", "channel", "index", "error_ms", "half_width_ms", "cycle_sum_s", "set", "true_m", "low_m",
                       "high_m", "result"], rows)
