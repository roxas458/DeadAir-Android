package org.openxray.android;

import android.app.Activity;
import android.content.Intent;
import android.content.UriPermission;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.widget.*;
import android.view.ViewGroup;
import android.view.Gravity;

public final class DeadAirLauncherActivity extends Activity {
    private static final int PICK = 42;
    private static final int[] SCALES = {50, 67, 80, 100};
    private static final int[] DISTANCES = {40, 60, 80, 100};
    private SharedPreferences prefs;
    private TextView folder;
    private Button start;
    private TextView deviceStatus;
    private Spinner scale, distance;

    private int dp(int n) { return Math.round(n * getResources().getDisplayMetrics().density); }
    private TextView label(String value, int size, int color) {
        TextView view = new TextView(this);
        view.setText(value); view.setTextSize(size); view.setTextColor(color);
        view.setPadding(0, dp(8), 0, dp(8));
        return view;
    }
    private Spinner choice(LinearLayout layout, String name, int[] values, int saved) {
        layout.addView(label(name, 14, 0xffc7c5b7));
        Spinner spinner = new Spinner(this);
        String[] options = new String[values.length];
        int selected = 0;
        for (int i = 0; i < values.length; i++) {
            options[i] = values[i] + "%";
            if (values[i] == saved) selected = i;
        }
        ArrayAdapter<String> adapter = new ArrayAdapter<>(this,
            android.R.layout.simple_spinner_item, options);
        adapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
        spinner.setAdapter(adapter); spinner.setSelection(selected);
        layout.addView(spinner, new LinearLayout.LayoutParams(-1, dp(48)));
        return spinner;
    }
    private boolean readable(String value) {
        if (value.isEmpty()) return false;
        for (UriPermission p : getContentResolver().getPersistedUriPermissions())
            if (p.isReadPermission() && p.getUri().equals(Uri.parse(value))) return true;
        return false;
    }
    private void refresh() {
        String value = prefs.getString("tree", "");
        boolean ready = readable(value);
        folder.setText(ready ? Uri.parse(value).getLastPathSegment() : "Каталог не выбран");
        boolean vulkan = getPackageManager().hasSystemFeature(
            android.content.pm.PackageManager.FEATURE_VULKAN_HARDWARE_LEVEL);
        boolean arm64 = java.util.Arrays.asList(android.os.Build.SUPPORTED_ABIS).contains("arm64-v8a");
        deviceStatus.setText((arm64 ? "ARM64" : "ARM64 не поддерживается") +
            "  /  " + (vulkan ? "Vulkan доступен" : "Vulkan не обнаружен"));
        start.setEnabled(ready && arm64 && vulkan);
    }
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        prefs = getSharedPreferences("dead_air_launcher", MODE_PRIVATE);
        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        LinearLayout layout = new LinearLayout(this);
        layout.setOrientation(LinearLayout.VERTICAL);
        layout.setPadding(dp(24), dp(28), dp(24), dp(24));
        layout.setBackgroundColor(0xff171916);
        scroll.addView(layout);
        TextView title = label("DEAD AIR", 36, 0xffe6e2d4);
        title.setTypeface(android.graphics.Typeface.DEFAULT, android.graphics.Typeface.BOLD);
        layout.addView(title);
        layout.addView(label("ANDROID  /  0.6.1 DEV", 13, 0xffb6a36d));
        layout.addView(label("Игровые ресурсы Dead Air 0.98b", 18, 0xffe6e2d4));
        deviceStatus = label("", 13, 0xffb6a36d);
        layout.addView(deviceStatus);
        folder = label("", 14, 0xffb8b8ac);
        folder.setTextIsSelectable(true);
        layout.addView(folder);
        Button pick = new Button(this);
        pick.setText("Выбрать папку игры");
        pick.setAllCaps(false);
        pick.setOnClickListener(v -> {
            Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE);
            i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION |
                Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION | Intent.FLAG_GRANT_PREFIX_URI_PERMISSION);
            startActivityForResult(i, PICK);
        });
        layout.addView(pick);
        scale = choice(layout, "Разрешение рендера", SCALES, prefs.getInt("scale", 67));
        distance = choice(layout, "Дальность прорисовки", DISTANCES, prefs.getInt("distance", 80));
        start = new Button(this);
        start.setText("Запустить Dead Air");
        start.setAllCaps(false);
        start.setMinHeight(dp(56));
        start.setBackgroundTintList(android.content.res.ColorStateList.valueOf(0xff9b8654));
        start.setTextColor(0xff171916);
        start.setOnClickListener(v -> {
            String tree = prefs.getString("tree", "");
            if (!readable(tree)) { refresh(); return; }
            int s = SCALES[scale.getSelectedItemPosition()];
            int d = DISTANCES[distance.getSelectedItemPosition()];
            prefs.edit().putInt("scale", s).putInt("distance", d).apply();
            Intent i = new Intent(this, OpenXRayActivity.class);
            i.putExtra(OpenXRayActivity.EXTRA_GAME_DATA_URI, tree);
            i.putExtra(OpenXRayActivity.EXTRA_PROFILE_ID, "dead-air");
            i.putExtra(OpenXRayActivity.EXTRA_PROFILE_NAME, "Dead Air");
            i.putExtra(OpenXRayActivity.EXTRA_RENDER_SCALE, s);
            i.putExtra(OpenXRayActivity.EXTRA_VIEW_DISTANCE, d);
            i.putExtra(OpenXRayActivity.EXTRA_ENGINE_ARGUMENTS, "");
            try {
                android.util.Log.i("DeadAirLauncher", "Starting native runtime; scale=" + s + "; distance=" + d);
                startActivity(i);
            } catch (RuntimeException e) {
                android.util.Log.e("DeadAirLauncher", "Unable to start engine activity", e);
                Toast.makeText(this, "Не удалось запустить движок. Проверьте журнал.", Toast.LENGTH_LONG).show();
            }
        });
        layout.addView(start);
        layout.addView(label("Экспериментальная сборка. Требуются оригинальные игровые файлы. Совместимость кампании не подтверждена.", 13, 0xffb8b8ac));
        Button about = new Button(this);
        about.setText("О проекте и лицензиях");
        about.setAllCaps(false);
        about.setOnClickListener(v -> new android.app.AlertDialog.Builder(this)
            .setTitle("Dead Air Android")
            .setMessage("Неофициальная адаптация.\n\nGSC Game World — X-Ray и S.T.A.L.K.E.R.\nDead Air team — оригинальный мод.\nOpenXRay contributors и OpenXRdroid16 (rolipayr15 / BardOwOeSaLo) — основа движка и Android-порта.\n\nПолные уведомления и лицензии сохраняются в исходниках и документации проекта.")
            .setPositiveButton("OK", null).show());
        layout.addView(about);
        setContentView(scroll);
        refresh();
    }
    @Override protected void onResume() { super.onResume(); if (folder != null) refresh(); }
    @Override protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode != PICK || resultCode != RESULT_OK || data == null || data.getData() == null) return;
        try {
            Uri uri = data.getData();
            getContentResolver().takePersistableUriPermission(uri, Intent.FLAG_GRANT_READ_URI_PERMISSION);
            prefs.edit().putString("tree", uri.toString()).apply();
        } catch (SecurityException e) {
            Toast.makeText(this, "Не удалось сохранить доступ к папке", Toast.LENGTH_LONG).show();
        }
        refresh();
    }
}
