"""Correct the future 41°F growing-season input; replay and verify the original rules.

Run on a clean checkout with the original score files, not on already-corrected
outputs. Dependencies: numpy, pandas, pyarrow, geopandas, xarray, h5netcdf, h5py.
"""
from pathlib import Path
import json
import sys

import geopandas as gpd
import numpy as np
import pandas as pd
import xarray as xr

BASE = "growing_season_41F_w1976_2005_historical"
DELTA = "growing_season_41F_w2036_2065_"
SCENARIOS = ("historical", "mid_century_medium_carbon", "mid_century_high_carbon")
PATHWAYS = ("historical", "rcp45", "rcp85")
COMPONENTS = dict(Photoperiod="photoperiod", Climate_Zone="climate_zone",
                  Temperature="temperature", Rainfall="rainfall", Hardiness="hardiness", pH="pH")
RECOMMENDATIONS = ("Recommended_Crops_Historical", "Recommended_Crops_Mid_Century_Medium_Carbon",
                   "Recommended_Crops_Mid_Century_High_Carbon")
OVERLAP = tuple("cdl_crops_in_" + s + "_recommendations" for s in
                ("historical", "mid_century_medium", "mid_century_high"))
JACCARD = ("jaccard_hist_mid_medium", "jaccard_hist_mid_high", "jaccard_mid_medium_mid_high")
PAIRS = ((0, 1), (0, 2), (1, 2))
CROP_INFO = ["Scientific_Name", "Common_Name", "Notes"]


def temperature(fields, crops, pathway, corrected):
    """Apply the published temperature gates; only the future length input changes."""
    historic = pathway == "historical"
    period = "1970_2000" if historic else "2040_2069"
    length = fields[BASE] if historic else fields[DELTA + pathway]
    if not historic and corrected:
        length = fields[BASE] + length
    cond = lambda name: fields[f"{name}_{period}_{pathway}"].to_numpy()[:, None]
    crop = lambda name: crops[name].to_numpy()[None, :]
    mean = cond("mean_summer_temperature")
    length_ok = length.to_numpy()[:, None] >= crop("Crop_Cycle_Min")
    summer_ok = cond("minimum_summer_temperature") > crop("Killing_Temp_Growth_F")
    annual = np.array([span == "annual" for span in crops["Life_Span"]])[None, :]
    winter_ok = cond("minimum_annual_temperature") > crop("Killing_Temp_Rest_F")
    absolute = (mean >= crop("Temp_Abs_Min_F")) & (mean <= crop("Temp_Abs_Max_F"))
    optimal = (mean >= crop("Temp_Opt_Min_F")) & (mean <= crop("Temp_Opt_Max_F"))
    return np.where(length_ok & summer_ok & (annual | winter_ok) & absolute,
                    np.where(optimal, 1.0, 0.5), -1.0)


def load_score(path):
    return xr.load_dataarray(path, engine="h5netcdf")


def top_sets(matrix):
    return [[tuple(np.flatnonzero(row == row.max()).tolist())
             for row in matrix[:, :, j]] for j in range(3)]


def similarity(sets):
    return [[len(a & b) / len(a | b) for a, b in zip(map(set, sets[i]), map(set, sets[j]))]
            for i, j in PAIRS]


def main(root):
    data = root / "data"
    exports = data / "fields"
    scores = data / "scores"
    temp_input = gpd.read_parquet(exports / "csb_sample_with_temperature_data.parquet")
    crops = pd.read_pickle(data / "crops/EcoCrop_Complete.pickle")
    info = pd.read_csv(data / "crops/crop_view_data.csv")
    crops["Common_Name"] = info["Common_names"].fillna("")
    crops["Notes"] = info["Notes"].fillna("")
    crops[CROP_INFO] = crops[CROP_INFO].fillna("")
    matrices = {key: load_score(scores / f"score_matrix_{name}.nc") for key, name in COMPONENTS.items()}
    old_temp = matrices["Temperature"]
    old_overall = load_score(scores / "score_matrix_overall_sum.nc")
    assert temp_input["CSBID"].is_unique
    temp_input = temp_input.set_index("CSBID", drop=False).loc[old_temp.fields.values].reset_index(drop=True)
    matrices = {key: matrix.sel(fields=old_temp.fields.values) for key, matrix in matrices.items()}
    for matrix in [*matrices.values(), old_overall]:
        assert matrix.dims == ("fields", "crops", "scenarios")
        np.testing.assert_array_equal(matrix.fields, temp_input["CSBID"])
        np.testing.assert_array_equal(matrix.crops, crops["Scientific_Name"])
    new_temp = old_temp.copy(deep=True)
    for j, pathway in enumerate(PATHWAYS):
        np.testing.assert_array_equal(temperature(temp_input, crops, pathway, False), old_temp.values[:, :, j])
        if j:
            new_temp.values[:, :, j] = temperature(temp_input, crops, pathway, True)
            temp_input[f"growing_season_41F_length_w2036_2065_{pathway}"] = temp_input[BASE] + temp_input[DELTA + pathway]
    summed = sum(matrix.values for matrix in matrices.values())
    np.testing.assert_array_equal(summed, old_overall.values)
    new_overall = old_overall.copy(deep=True)
    new_overall.values[:, :, 1:] += new_temp.values[:, :, 1:] - old_temp.values[:, :, 1:]
    np.testing.assert_array_equal(new_temp.values[:, :, 0], old_temp.values[:, :, 0])
    np.testing.assert_array_equal(new_overall.values[:, :, 0], old_overall.values[:, :, 0])
    assert np.all(new_temp.values >= old_temp.values), "Unexpected reduction in the temperature score"
    matrices["Temperature"] = new_temp
    before = top_sets(old_overall.values)
    after = top_sets(new_overall.values)
    before_dry = top_sets(old_overall.values - matrices["Rainfall"].values)
    after_dry = top_sets(new_overall.values - matrices["Rainfall"].values)
    final = gpd.read_parquet(exports / "csb_sample_with_final_data.parquet")
    np.testing.assert_array_equal(final["CSBID"], old_temp.fields)
    for j, s in enumerate(SCENARIOS):
        assert list(map(tuple, final[s + "_Crop_Indices"])) == before[j]
        assert list(map(tuple, final[s + "_Crop_Indices_no_rainfall"])) == before_dry[j]
    old_j, new_j = similarity(before), similarity(after)
    for k, key in enumerate(JACCARD):
        np.testing.assert_allclose(final[key], old_j[k], rtol=0, atol=1e-14)
    profiles = list(map(set, final["EcoCrop2016_2023"]))
    map_dir = root / "docs/map"
    fields_map = json.loads((map_dir / "fields.json").read_text())
    score_map = json.loads((map_dir / "scores.json").read_text())
    field_by_id = {csbid: i for i, csbid in enumerate(final["CSBID"])}
    # Preserve historical map IDs and colors. Reuse an existing color for the same crop set.
    styles = {}
    for j, scenario in enumerate(SCENARIOS):
        for i, cropset in enumerate(before[j]):
            styles.setdefault(cropset, (int(final[scenario + "_cropset_id"].iloc[i]),
                                        final[scenario + "_cropset_color"].iloc[i]))
    import colorsys
    next_id = max(style[0] for style in styles.values()) + 1
    for final_set in after[1] + after[2]:
        if final_set not in styles:
            k = next_id
            rgb = colorsys.hsv_to_rgb(k * 0.618033988749895 % 1, 0.57, 0.77)
            styles[final_set] = (k, "#" + "".join(f"{round(x * 255):02x}" for x in rgb) + "ff")
            next_id += 1
    row_ids = {tuple(row): i for i, row in enumerate(fields_map["cropRows"])}
    set_ids = {tuple(s): i for i, s in enumerate(fields_map["cropSets"])}
    crop_text = list(crops[CROP_INFO].itertuples(index=False, name=None))
    def popup_id(indices):
        ids = []
        for index in indices:
            row = crop_text[index]
            if row not in row_ids:
                row_ids[row] = len(fields_map["cropRows"])
                fields_map["cropRows"].append(list(row))
            ids.append(row_ids[row])
        key = tuple(ids)
        if key not in set_ids:
            set_ids[key] = len(fields_map["cropSets"])
            fields_map["cropSets"].append(ids)
        return set_ids[key]

    profile_counts = []
    for j, s in enumerate(SCENARIOS):
        def matches(sets):
            return [int(bool(a & set(b))) for a, b in zip(profiles, sets[j])]
        assert matches(before) == final[OVERLAP[j]].tolist()
        assert matches(before_dry) == final[OVERLAP[j] + "_no_rainfall"].tolist()
        profile_counts.append([sum(matches(before)), sum(matches(after)), sum(matches(after_dry))])
        if not j:
            continue
        for suffix, values, matrix in (("", after, new_overall.values),
                                       ("_no_rainfall", after_dry, new_overall.values - matrices["Rainfall"].values)):
            final[s + "_Crop_Indices" + suffix] = [list(x) for x in values[j]]
            final[s + "_Max_Score" + suffix] = matrix[:, :, j].max(axis=1)
            final[s + "_N_Crops" + suffix] = list(map(len, values[j]))
        key = RECOMMENDATIONS[j] + "_html"
        html_by_set = {}
        html_values = final[key].tolist()
        for i, indices in enumerate(after[j]):
            if before[j][i] != indices:
                if indices not in html_by_set:
                    html_by_set[indices] = crops.iloc[list(indices)][CROP_INFO].to_html(index=False, escape=True)
                html_values[i] = html_by_set[indices]
        final[key] = html_values
        final[s + "_cropset_id"] = [styles[k][0] for k in after[j]]
        final[s + "_cropset_color"] = [styles[k][1] for k in after[j]]
        final[OVERLAP[j]] = matches(after)
        final[OVERLAP[j] + "_yes_no"] = ["Yes" if n else "No" for n in matches(after)]
        final[OVERLAP[j] + "_no_rainfall"] = matches(after_dry)
        for feature in fields_map["features"]:
            props = feature["properties"]
            i = field_by_id[props["CSBID"]]
            if before[j][i] != after[j][i]:
                props[key] = popup_id(after[j][i])
            for name in (s + "_cropset_id", s + "_cropset_color", OVERLAP[j], OVERLAP[j] + "_yes_no"):
                value = final[name].iloc[i]
                props[name] = value.item() if hasattr(value, "item") else value
    for key, values in zip(JACCARD, new_j):
        final[key] = values
        for feature in fields_map["features"]:
            props = feature["properties"]
            props[key] = values[field_by_id[props["CSBID"]]]

    actual_path = exports / "csb_sample_with_actual_crop_scores.parquet"
    actual = pd.read_parquet(actual_path)
    score_properties = {f["properties"]["CSBID"]: f["properties"] for f in score_map["features"]}
    assert set(score_properties) == set(actual["CSBID"])
    winner_changes = [0, 0]
    original_components = {**matrices, "Temperature": old_temp, "Overall": old_overall}
    updated_components = {**matrices, "Overall": new_overall}
    for s in SCENARIOS:
        prefix = "Actual_" + s + "_"
        actual[prefix + "Crop_Index"] = -1
        actual[prefix + "Scientific_Name"] = ""
        actual[prefix + "Common_Name"] = ""
    for row, csbid in actual["CSBID"].items():
        i = field_by_id[csbid]
        candidates = np.array([k for k in final["EcoCrop2016_2023"].iloc[i] if 0 <= k < len(crops)])
        for j, s in enumerate(SCENARIOS):
            prefix = "Actual_" + s + "_"
            old_scores = old_overall.values[i, candidates, j]
            assert actual.at[row, prefix + "Overall"] == old_scores.max()
            # Keep the recorded per-component values when the same winning crop
            # still ties for first. Match its score fingerprint, not the shared
            # original popup name (which was not scenario-specific).
            possible = candidates[old_scores == old_scores.max()]
            for category, matrix in original_components.items():
                possible = possible[matrix.values[i, possible, j] == actual.at[row, prefix + category]]
            assert len(possible), (csbid, s)
            if not j:
                winner = possible[0]
            else:
                new_scores = new_overall.values[i, candidates, j]
                still_best = possible[new_overall.values[i, possible, j] == new_scores.max()]
                winner = still_best[0] if len(still_best) else candidates[new_scores.argmax()]
                winner_changes[j - 1] += int(winner not in possible)
                for category, matrix in updated_components.items():
                    value = float(matrix.values[i, winner, j])
                    actual.at[row, prefix + category] = value
                    score_properties[csbid][prefix + category] = value
            for name, value in zip(("Crop_Index", "Scientific_Name", "Common_Name"),
                                   (int(winner), *crop_text[winner][:2])):
                actual.at[row, prefix + name] = value
                score_properties[csbid][prefix + name] = value

    stats = {
        "fields": len(final), "crops": len(crops),
        "temperature_pairs_changed": np.count_nonzero(old_temp.values != new_temp.values, axis=(0, 1)).tolist(),
        "overall_pairs_changed": np.count_nonzero(old_overall.values != new_overall.values, axis=(0, 1)).tolist(),
        "fields_top_set_changed": [sum(a != b for a,b in zip(x,y)) for x,y in zip(before,after)],
        "fields_max_score_changed": np.count_nonzero(old_overall.values.max(axis=1) != new_overall.values.max(axis=1), axis=0).tolist(),
        "mean_jaccard_before": np.mean(old_j, axis=1).tolist(),
        "mean_jaccard_after": np.mean(new_j, axis=1).tolist(),
        "matching_fields_before_after_after_without_rainfall": profile_counts,
        "recorded_profile_winner_changes_future": winner_changes,
    }
    print(json.dumps(stats, indent=2))
    (root / "docs/correction-statistics.json").write_text(json.dumps(stats, indent=2) + "\n")
    # Copy with lossless compression and verify the saved product before replacing.
    for score, filename in [(new_temp, "score_matrix_temperature.nc"), (new_overall, "score_matrix_overall_sum.nc")]:
        dest = scores / filename
        tmp = scores / (filename + ".tmp")
        name = score.name or "__xarray_dataarray_variable__"
        score.to_netcdf(tmp, engine="h5netcdf", encoding={name: {"zlib": True, "complevel": 4}})
        xr.testing.assert_identical(load_score(tmp), score)
        tmp.replace(dest)
    temp_input.to_parquet(exports / "csb_sample_with_temperature_data.parquet")
    final.to_parquet(exports / "csb_sample_with_final_data.parquet")
    actual.to_parquet(actual_path)
    # This pre-final notebook export was serialized as a pickle despite its extension.
    intermediate = pd.read_pickle(exports / "csb_sample_with_jaccard_comparisons6.parquet")
    np.testing.assert_array_equal(intermediate["CSBID"], final["CSBID"])
    for name in intermediate.columns.intersection(final.columns):
        intermediate[name] = final[name]
    for j in (1, 2):
        intermediate[RECOMMENDATIONS[j]] = [crops.iloc[list(indices)][CROP_INFO] for indices in after[j]]
    intermediate.to_pickle(exports / "csb_sample_with_jaccard_comparisons6.pkl.gz",
                           compression={"method": "gzip", "compresslevel": 6, "mtime": 0})
    (exports / "csb_sample_with_jaccard_comparisons6.parquet").unlink()
    for name, content in [("fields", fields_map), ("scores", score_map)]:
        (map_dir / f"{name}.json").write_text(json.dumps(content, ensure_ascii=False, allow_nan=False, separators=(",", ":")))


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1])
