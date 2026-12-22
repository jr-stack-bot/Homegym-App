/* Homegym · Datenschutz-Erklärung für Health Connect · @ Joschy */
package de.joschy.homegym;

import android.app.Activity;
import android.os.Bundle;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

/** Zeigt Android an, wenn in Health Connect „Datenschutzerklärung“ zu Homegym angetippt wird (Manifest: VIEW_PERMISSION_USAGE + HEALTH_PERMISSIONS). */
public class HealthInfoActivity extends Activity {
    static final String TEXT = "Homegym liest aus Health Connect nur Schlaf und Puls – schreiben oder löschen kann die App dort nichts.\n\n"
            + "Schlaf: als Vorschlag im Morgen-Check.\nPuls: Durchschnitt, Maximum und Verlauf für die Zeit deiner Trainings.\n\n"
            + "Die Daten bleiben auf dem Handy. Homegym hat keine Internet-Berechtigung und sendet nichts. Übernommene Werte stehen bei deinen anderen Trainingsdaten: "
            + "in der App, in Backups und Exporten, die du selbst anlegst, und – falls eingeschaltet – in der Android-Datensicherung deines Handys.\n\n"
            + "Die Freigabe kannst du jederzeit in Health Connect zurücknehmen. Keine medizinische Auswertung.\n\nHomegym @ Joschy";

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        float d = getResources().getDisplayMetrics().density;
        LinearLayout l = new LinearLayout(this);
        l.setOrientation(LinearLayout.VERTICAL);
        l.setPadding((int) (24 * d), (int) (40 * d), (int) (24 * d), (int) (32 * d));
        TextView h = new TextView(this);
        h.setText("Schlaf und Puls in Homegym");
        h.setTextSize(22);
        TextView t = new TextView(this);
        t.setText(TEXT);
        t.setTextSize(16);
        t.setPadding(0, (int) (16 * d), 0, (int) (20 * d));
        Button x = new Button(this);
        x.setText("Schließen");
        x.setMinHeight((int) (48 * d));
        x.setOnClickListener(new View.OnClickListener() { public void onClick(View v) { finish(); } });
        l.addView(h); l.addView(t); l.addView(x);
        ScrollView s = new ScrollView(this);
        s.setFitsSystemWindows(true);
        s.addView(l);
        setContentView(s);
    }
}
