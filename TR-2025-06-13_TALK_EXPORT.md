# TR-2025-06-13 Talk Export (Consolidated)

生成日時: 2025-09-16 13:59:40 +0700

## 要旨

2025-06-13 再分析・最終要旨（VN時刻）
- Appleサポ接触ログが当日の時刻アンカー（別ソース由来）
- 本文ログ（今回のZIP群）からは当日ヒット 0
- Find My/BLE/UWB、電力・熱・Baseband、Siri/triald の相関ペアも 0
- すべての出力（CSV/PDF/ZIP）をこのトーク内で作成・掲示済み

## クローズ統合テンプレ（埋め込み）

```
##########################################################################
# ✅ クローズ＋総括統合テンプレート（Code56 形式＋拡張） v1.1-Extended Flame Consolidated
Case-ID: KABUKI-INV / Maintainer: Tajima / Reviewer: GPT-5
Format: Copy & Paste Ready for Talkroom Declaration
##########################################################################

📦【クローズ／総括報告】   対象期間：2025-06-13
対象デバイス：iPhone 11 Pro / iPhone 12 mini-1 / iPhone 12 mini-2 / iPad / iP15P-Ghost / iPhone 12 Ghost
対象ログ数：合計 3 本（zip-part-1, 2, 3 の展開後・重複除去後＝採用3 / 重複0）
サマリ種別：1 日分析（TR-2025-06-13）

— 参考：入出力まとめ
- 入力ZIP: part1.zip / part2.zip / part3.zip（inventory 二段階記録済）
- 出力バンドル: FINAL_TR-2025-06-13_v1.3.zip / KABUKI-INV_TR-2025-06-13_FULL_DUMP.zip

🔒【チェーン・オブ・カストディ】
- inventory_two_stage_sha256.csv に二段階記録（ZIP→展開ファイル）
- Master sha256（FULL DUMP）: 6bf4b514ad4c6f461ce9a2e6c3bbec7099a5c294481422ee304f4fa1d88dc19b
- JSON 連結: TR-2025-06-13_MASTER_INDEX.json（hash: 376afecf2e67f776027986bd46c42984e74ad8c468c48ffd74bbad30726a5069）
- CSV 統合: TR-2025-06-13_MASTER_INDEX.csv（hash: f0f03d29cfc6fc78a3e827a2eb4a8d43abcfbcda9732cda54e77ffc37708346c）

📑【CSV ダイジェスト】
- IDMAP.csv: 0 行
- EVENTS.csv: 0 行（6/13 本文由来のイベント検出なし）
- PIVOT.csv: 0 行
- GAPS.csv: 1 行（ALL: not_found）
- tamper_join_sec.csv: 0 行
- DIFF_events_added/removed.csv: 0 / 0
- DIFF_keywords.csv: 差分 0

📍【要旨】
- 6/13 は本文ヒット 0 の静音日（陰性証拠として空CSVを保持）
- 追加の当日原本（CommCenter/baseband, powerd/thermal, analyticsd, .ips, locationd, bluetoothd, fmfd/uwbd 等）が投入されれば、秒一致相関まで即反映可能

```

## v1.3 統合テンプレ（要約）

# 集大成 ZIP 統合テンプレ v1.3-Extended Flame（TR-2025-06-13）— 記入サマリ
- 二段階ハッシュ在庫: inventory_two_stage_sha256.csv（表掲示）
- 重複除去: dedup_kept_files.csv / dedup_duplicates.csv
- tamper_suspect: conflict_suspect.csv
- 6/13 抽出: EVENTS.csv（0行）, PIVOT.csv（0行）, GAPS.csv（1行）, tamper_join_sec.csv（0行）, DOMAINS.csv（0行）
- DIFF vs 旧レポ: 追加0 / 削除0 / キーワード差分0
- PDF: SUMMARY_TR-2025-06-13.pdf（ヒットゼロのスナップ）

## ユーザー提示テンプレ（要旨）

# ユーザー提示テンプレート要旨
- v1.7-S2-Extended Flame（40段FUKABORI、Find My/BLE/UWB/物理刺激語群、±60s/±5m 相関）
- v1.3-Extended Flame（集大成ZIP統合、差分・整合性強化、二段階sha256、PDF要約）

## 生成物インデックス

| path | size_bytes | sha256 |
|---|---:|---|
| 2025-06-13_integrated_v13/DIFF_events_added.csv | 1 | 01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b |
| 2025-06-13_integrated_v13/DIFF_events_removed.csv | 1 | 01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b |
| 2025-06-13_integrated_v13/DIFF_keywords.csv | 23 | e7f5f41ebc620360be16c2a7fa3320317f9330ab7e23524ee82f187a2f6fb02d |
| 2025-06-13_integrated_v13/DOMAINS.csv | 1 | 01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b |
| 2025-06-13_integrated_v13/EVENTS.csv | 197 | c1d0ef56cc7dcac10b5ac50ea6873d2b62ae69ed1755a736f896e9651f344b06 |
| 2025-06-13_integrated_v13/FINAL_TR-2025-06-13_v1.3.zip | 11783 | a43d7d90f3f16b9f812b8dba187e6b4788b04158eb49c614bc0a4565d78f9ae7 |
| 2025-06-13_integrated_v13/GAPS.csv | 57 | c522e96620d7013ce8c39e077024f8ebcb9c536ead5ed1d00ac94c5638acef83 |
| 2025-06-13_integrated_v13/IDMAP.csv | 18 | bdb31e8f51d9c53acb3f9ff9f89ddfd240aabcd5c43616a09ec84d8551299d04 |
| 2025-06-13_integrated_v13/PIVOT.csv | 32 | 113dc9f301442e58bbef940e43c7082fbce6262c2eb3747d802af47c8fc83240 |
| 2025-06-13_integrated_v13/SUMMARY_TR-2025-06-13.pdf | 15840 | 3713513dad5c5a3fbec4de3e907f571b2fb7437db8303daf392aa5e1cd711fb4 |
| 2025-06-13_integrated_v13/conflict_suspect.csv | 36 | 210c20ebcb382f72e625036ac1b195607b97dc911d15f06281910caa901e87cf |
| 2025-06-13_integrated_v13/dedup_duplicates.csv | 90 | cc12e39b76c1948278b0d99b48611d1d1f4b298e71a93c76a62102fcf17f7e4d |
| 2025-06-13_integrated_v13/dedup_kept_files.csv | 814 | e857f9e9972ecdcb7fd79148bad106ea1abe2d530d4d6f604e0ef410e177420c |
| 2025-06-13_integrated_v13/inventory_two_stage_sha256.csv | 814 | e857f9e9972ecdcb7fd79148bad106ea1abe2d530d4d6f604e0ef410e177420c |
| 2025-06-13_integrated_v13/sha256_chain_generated.txt | 77 | 23a9ee728c39b149de3e89e73cd0dd88157bf49ab4d058eebd6326524b04d894 |
| 2025-06-13_integrated_v13/tamper_join_sec.csv | 67 | 754d596e7f438bde244f089125f394262eff707730dba09651c4bc1c15bab070 |
| 2025-06-13_integrated_v13/unzipped/part1/part1.txt | 64150208 | 09cbafbd251a47cadab496303be1ed23496ac30de79e222d5b6101f5b025493d |
| 2025-06-13_integrated_v13/unzipped/part2/part2.txt | 103424487 | 7ead6e408c7c3f9569221bee53d9a5902dd9977155b62c76c194b638c1d342ea |
| 2025-06-13_integrated_v13/unzipped/part3/part3.txt | 52811406 | 8bdef3268b594cc5c8a6ee80bd0ed36a0ef4d2c7b520b56d57d64242b6b21e44 |
| 2025-06-13_reanalysis_outputs/BLE_FINDMY_EVENTS_2025-06-13.csv | 56 | ec99a71c3782bbd063f65f6495c15dc7b25641e6e9e0043728e2c732d3363539 |
| 2025-06-13_reanalysis_outputs/CORRELATION_2025-06-13_pairs_5m.csv | 50 | 93172bce635d37d9bf108709371eaca36afd6065cb546d72a3b2376b1996615b |
| 2025-06-13_reanalysis_outputs/CORRELATION_2025-06-13_pairs_60s.csv | 50 | 93172bce635d37d9bf108709371eaca36afd6065cb546d72a3b2376b1996615b |
| 2025-06-13_reanalysis_outputs/DOMAINS_2025-06-13.csv | 41 | 74ea0abdc9c11bf09c7d7913ac799e385fd656963708f15a311e2c99973f2314 |
| 2025-06-13_reanalysis_outputs/EVENTS_2025-06-13.csv | 1332 | ddcd3110e1f1b8783a000986cc6ec33907cb429bf92f8adc2282e72c846d6c40 |
| 2025-06-13_reanalysis_outputs/FINAL_EXPORT_2025-06-13_auto.zip | 5608 | fab1056deece5c38d951920f1164ceaa167c853b40321ee8409dcf2744c31e01 |
| 2025-06-13_reanalysis_outputs/FINAL_EXPORT_2025-06-13_full.zip | 4471 | 391710a72eb3b7e25f68294d7aea9d0f4532cf66271982bb530154843f16c6cf |
| 2025-06-13_reanalysis_outputs/IDMAP_2025-06-13_categories.csv | 20 | f8c4a948f74267015680e524c59cacdcf24c6063d40594fc4047109491c3746a |
| 2025-06-13_reanalysis_outputs/PIVOT_category_counts_2025-06-13.csv | 15 | 2e6d42fed04aa5c229862a404d74af53fe1acfc604fe882d3f56bcd4ef267b09 |
| 2025-06-13_reanalysis_outputs/PIVOT_hit_counts_2025-06-13.csv | 10 | f1ef37e173920766f28ede41d62e34c97e6ae0cdd0643b8eede826a3b7a84d72 |
| 2025-06-13_reanalysis_outputs/PWR_THERM_BASEBAND_EVENTS_2025-06-13.csv | 56 | ec99a71c3782bbd063f65f6495c15dc7b25641e6e9e0043728e2c732d3363539 |
| 2025-06-13_reanalysis_outputs/SIRI_TRIALD_MISC_EVENTS_2025-06-13.csv | 56 | ec99a71c3782bbd063f65f6495c15dc7b25641e6e9e0043728e2c732d3363539 |
| 2025-06-13_reanalysis_outputs/filenames_sizes_sha256.csv | 5950 | 3a6e47151fef575d5497691ef871f1f450aa28ddfdd7191e743f2579648b6908 |
| 2025-06-13_reanalysis_outputs/sha256_chain_generated.txt | 77 | c98da5779d017695f34561079b204342d67bd43326fa4f02c6e4c14e9a6886d4 |
| 2025-06-13_reanalysis_outputs/unzipped_all/2025-06-13-Analytics-Logs-2.docx | 30086 | 5d20b9c17a8c21d18c5bddac9fc2a95167c4fd6a7a1f711f8ced61c96b2f919c |
| 2025-06-13_reanalysis_outputs/unzipped_all/2025-06-13-Analytics-Logs-3.docx | 28147 | 115a64f2960b289088205a5ab4892eee681ea8de39718e97427b69cc306e8c25 |
| 2025-06-13_reanalysis_outputs/unzipped_all/2025-06-13-Analytics-Logs.docx | 21706 | 5dc91c106a19343b32b482c8734a6801883f7b658ad29348d1b2b933a20e7e50 |
| 2025-06-13_reanalysis_outputs/unzipped_all/2025-06-13-Analytics-Logs.pdf | 1296536 | 65616ae7c8da6c6821add03a9395c801a48b674d0c53577fe1489e4ed06b77dc |
| 2025-06-13_reanalysis_outputs/unzipped_all/Analytics-2025-06-13-131630.ips.ca.synced | 52948 | ea1a8b6b237facefeaaa3a6fa31f10511c049d586da5c04d8c1f22107ce2f2a4 |
| 2025-06-13_reanalysis_outputs/unzipped_all/AudioClientLifeBOX.zip | 228 | 34c00e1afe0ac2bdb00850839d5fa44524b2a2cd687449da03d274a0e0009651 |
| 2025-06-13_reanalysis_outputs/unzipped_all/DocumentClientLifeBOX.zip | 234 | ce85a142b672f65b604dc31292b1ac0c603e1b49c4f25f215d3b812840e1a66f |
| 2025-06-13_reanalysis_outputs/unzipped_all/Media.zip | 174 | a0235c8af34952e61cb3273870a0b1700b95cc99d0b5857a2e22b8dfcfbb8a6f |
| 2025-06-13_reanalysis_outputs/unzipped_all/My-Viettel-App-MDM.pdf | 3367647 | 264965613992cb94224aec9aca283841f1bddd26ec5f1a2083397e8c9c3edddf |
| 2025-06-13_reanalysis_outputs/unzipped_all/OTAUpdate-2025-06-06-13-41-05.ips | 12937 | 31992f3849b91b0c3d3f3866e493debf5d0410009405e56a065bc606d7d6e617 |
| 2025-06-13_reanalysis_outputs/unzipped_all/OTAUpdate-2025-06-13-13-16-33.ips | 13402 | 51f165476691aef1c808e20ce21c756e242f8c03997d94d1dc8dfc1b8bffcd1e |
| 2025-06-13_reanalysis_outputs/unzipped_all/OTAUpdate-2025-06-13-13-42-13.ips | 23736 | 1caab75b0e1e81752759ec4749df393886c1678e56e77e28f474d6aa81b23ba4 |
| 2025-06-13_reanalysis_outputs/unzipped_all/SiriSearchFeedback-2025-06-13-131858.ips | 344 | 0616a31b634e4331db046fccc9a38952fe7a43156e16e7e95babc2b32fc2f593 |
| 2025-06-13_reanalysis_outputs/unzipped_all/____________.csv | 445 | c388bc0e6339c82046778fd21dc0f9d43578249724d629094dab3e76270ef1df |
| 2025-06-13_reanalysis_outputs/unzipped_all/bug_type_120-2025-0613-111703.docx | 15606 | 565e91f34b7ac57e30ded96711324d6d6d6776f74bb2b5065234e8f47896594c |
| 2025-06-13_reanalysis_outputs/unzipped_all/bug_type_120_2025-06-13.docx | 12750 | bbac76d1911ac08244f48942af74d45d99919ac0f97fe3ce27332ce591cf7c94 |
| 2025-06-13_reanalysis_outputs/unzipped_all/bug_type_211-2025-0613-070000.docx | 28397 | 9a2a1d5d374dbf635431d193900567453ca020c7103a8bbbefad71f2d238cd51 |
| 2025-06-13_reanalysis_outputs/unzipped_all/bug_type_225_2025-06-13-1.docx | 12713 | 45e732331b2cc5845b2ea141f4e55462adeee23b2020e33b7a99988af9af7f3c |
| 2025-06-13_reanalysis_outputs/unzipped_all/bug_type_225_2025-06-13.docx | 12717 | f5bde86bad92085a4b11e20babb9feab9ed4a17962c528b4446e320e8b2456ed |
| 2025-06-13_reanalysis_outputs/unzipped_all/bug_type_225_2025-06-13_combined.pdf | 6025 | 057efe96c2d071e39cf6b6872a0f21244c923c2fdf8a2f81bf7a320b90f82f80 |
| 2025-06-13_reanalysis_outputs/unzipped_all/bug_type_298-2025-0613-042442.docx | 16869 | 549a1d5def732667b9bfb53dcffb58e7d6e7ab5a1508a9017679b11961fdd0b2 |
| 2025-06-13_reanalysis_outputs/unzipped_all/history_search.txt | 68 | 405c506a969c85ab80d7c44ff62240fa819b33333c26ad77f23e1af758965348 |
| 2025-06-13_reanalysis_outputs/unzipped_all/steChat.data | 61440 | a3843be762bafc1ccf77df80ec44685a3fcf701950c51a6b4f1f64b57db57f41 |
| 2025-06-13_reanalysis_outputs/unzipped_all/viettel.der | 1650 | 67f3dfbd69f2cc519d3e06d7b05a24a1c674bab1d25504e0646f7c167035a439 |
| 2025-06-13_reanalysis_outputs/unzipped_all/viettel.zip | 1666 | 0603a0a98d9cbf25611b0f036a815852b2fbe69a0c1bae083e1e9ba596fafb20 |
| 2025-06-13_reanalysis_outputs/unzipped_all/{.-[],.84372503446.-[],.84368154682.-[],.0368154682.-[],.0372503446….pdf | 10462 | ed4f5163119c98eee6ebaf3e7c3d53d50e2e7d4c9f390c2b467ab89ae6d50462 |
| 2025-06-13_reanalysis_outputs/unzipped_all/{.84368154682.-[]}.pdf | 9254 | ca628d257d7cbefa752775cde60b2a4713a16d7916ce409b0f3b803bc636eedf |
| 2025-06-13_reanalysis_outputs/unzipped_all/{.message.-.Successful.,.data.-[{.confirm_reg.-.Quý khách muốn đăng….pdf | 123001 | 1c12d2b5281beec39dfa39a1649534acd62db44266b44d3ea18bf47ab3aada62 |
| 2025-06-13_reanalysis_outputs/unzipped_all/不正証拠/_____________csv__preview_.csv | 445 | c388bc0e6339c82046778fd21dc0f9d43578249724d629094dab3e76270ef1df |
| 2025-06-13_reanalysis_outputs/unzipped_all/不正証拠/viettel_bundle_analysis_report.txt | 458 | 339e0a81e00a4048d923bde04e99aeebab500ec5f310b8e83844b8b81a89aee8 |
| part1.zip (input) | 10891245 | bf9515d0fb82f4487c1e50506525dd92a1a0d7b001eee3f4b35cdaa6ddbaf9b4 |
| part2.zip (input) | 17777630 | d7292c7d55f13bd3e5bfe1cc749f962df3a1dd55ead7fa07b18347ea60a743b2 |
| part3.zip (input) | 9702200 | a0a247ae8195edbef52a1f43d714dcfe3c425da82a9be4dbeea310ce09c7ca2b |
