package org.deadair.android;

import android.app.Activity;
import android.content.pm.PackageManager;
import android.os.Bundle;
import android.widget.TextView;

public final class MainActivity extends Activity {
    private static native String nativeStatus();

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        TextView view = new TextView(this);
        view.setTextSize(18);
        view.setPadding(32, 48, 32, 32);
        view.setText("Dead Air Android 0.2.0\n\nDevelopment diagnostics\nChecking native runtime...");
        setContentView(view);
        new Thread(() -> {
            String status;
            try {
                System.loadLibrary("deadair_probe");
                status = nativeStatus();
            } catch (LinkageError e) {
                status = "JNI load failed: " + e.getMessage();
            }
            boolean vulkan = getPackageManager().hasSystemFeature(
                PackageManager.FEATURE_VULKAN_HARDWARE_LEVEL);
            final String result = "Dead Air Android 0.2.0\n\nDevelopment diagnostics\n"
                + status + "\nVulkan feature: " + vulkan
                + "\nEngine integration pending.";
            runOnUiThread(() -> { if (!isDestroyed()) view.setText(result); });
        }, "native-diagnostics").start();
    }
}
