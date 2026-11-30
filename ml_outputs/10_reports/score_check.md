# Score check (safety scoring)

Experienced-rider rides (named by the team): run_20261018T165607, run_20261018T170104, run_20261018T160306, run_20261004T171924

- run_20261018T165607: overall 3.5, rank 22/22 of the fully measured rides
- run_20261018T170104: overall 5.1, rank 15/22 of the fully measured rides
- run_20261018T160306: overall 9.6, PARTIAL score (vibration ride) - not ranked
- run_20261004T171924: not in the labelled dataset, cannot be scored

Rider groups (fully measured rides only):

- female: 19 rides, median overall 5.9, harsh moments 69, critical 0
- male: 3 rides, median overall 4.5, harsh moments 11, critical 0
- experienced: 2 rides, median overall 4.3, harsh moments 11, critical 0
- not experienced: 20 rides, median overall 5.9, harsh moments 69, critical 0

```
rank                 run  overall  base  harsh  critical  partial  experienced gender  cat_braking  cat_smoothness  cat_speed_breakers  cat_starting  cat_turns
   1 run_20261018T165110     7.53  7.78      1         0    False        False female         8.93            7.89                6.13          9.19       6.70
   2 run_20261018T175356     7.09  7.59      2         0    False        False   male         9.23            5.40                7.32         10.00       7.81
   3 run_20261016T174457     6.89  6.89      0         0    False        False female         9.20            6.49                4.10          9.53       5.37
   4 run_20261018T163617     6.73  6.98      1         0    False        False female         9.51            4.49                5.06          9.33       7.83
   5 run_20261016T172550     6.60  7.10      2         0    False        False female         9.37            6.68                3.28          8.43       7.11
   6 run_20261018T172449     6.59  7.34      3         0    False        False female         9.81            5.99                4.78          9.25       7.25
   7 run_20261116T175101     6.59  6.84      1         0    False        False female         9.70            5.90                3.63          6.58       7.22
   8 run_20261004T173822     6.53  7.28      3         0    False        False female         9.04            5.93                6.71          9.54       6.41
   9 run_20261004T170013     6.14  6.89      3         0    False        False female         9.44            6.22                2.65          7.19       7.73
  10 run_20261016T175118     5.99  6.99      4         0    False        False female         9.50            5.06                5.15          8.29       7.49
  11 run_20261016T174017     5.91  6.66      3         0    False        False female         9.51            6.09                4.60          5.05       6.28
  12 run_20261003T172454     5.76  6.26      2         0    False        False female         9.14            5.32                4.39          3.42       6.90
  13 run_20261018T164655     5.61  6.11      2         0    False        False female          NaN            5.77                3.83          9.05       6.87
  14 run_20261116T180118     5.18  6.68      6         0    False        False female         9.46            5.59                2.80          9.39       6.40
  15 run_20261018T170104     5.10  5.85      3         0    False         True female         5.76            7.45                3.18          5.62       5.68
  16 run_20261018T161940     4.46  5.46      4         0    False        False   male         9.34            2.49                3.39          9.52       4.59
  17 run_20261018T173551     4.35  6.35      9         0    False        False female         9.16            4.06                5.45          6.58       6.84
  18 run_20261003T173043     4.35  5.85      6         0    False        False female         9.55            3.13                3.19          9.25       5.58
  19 run_20261018T174914     4.25  5.50      5         0    False        False   male         7.67            3.17                4.73          5.03       7.08
  20 run_20261116T181551     4.14  5.14      4         0    False        False female         8.95            3.67                2.70          4.16       4.91
  21 run_20261004T172847     3.90  5.90      8         0    False        False female         9.54            3.06                4.56          7.75       5.69
  22 run_20261018T165607     3.51  5.51      8         0    False         True female         4.50            5.11                2.60          8.84       7.89
   - run_20261018T160306     9.64  9.64      0         0     True         True female         9.73             NaN                 NaN          9.42        NaN
   - run_20261018T150500     9.48  9.48      0         0     True        False   male         9.48             NaN                 NaN          9.48        NaN
   - run_20261018T155402     9.32  9.32      0         0     True        False female         9.67             NaN                 NaN          8.44        NaN
   - run_20261018T161137     8.19  8.19      0         0     True        False   male         9.29             NaN                 NaN          5.45        NaN
   - run_20261018T154542     7.82  8.32      2         0     True        False female         9.58             NaN                 NaN          5.17        NaN
   - run_20261016T171847     7.47  8.47      4         0     True        False female         9.88             NaN                 NaN          4.93        NaN
```
