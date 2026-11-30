package dev.clickautomator.mobile;
import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;
import android.provider.Settings;
import android.view.View;
import android.widget.*;

public class Desk extends Activity {
    LinearLayout panel;
    EditText points, interval, cycles;
    TextView status;
    void text(String s,int size){TextView t=new TextView(this);t.setText(s);t.setTextSize(size);panel.addView(t);}
    EditText field(String label,String key,String fallback,boolean numeric){
        text(label,16);EditText e=new EditText(this);if(numeric)e.setInputType(2);
        e.setText(getPreferences(0).getString(key,fallback));panel.addView(e);return e;
    }
    void button(String label, View.OnClickListener f){Button b=new Button(this);b.setText(label);b.setOnClickListener(f);panel.addView(b);}
    public void onCreate(Bundle b){super.onCreate(b);
        ScrollView scroll=new ScrollView(this);panel=new LinearLayout(this);panel.setOrientation(1);
        panel.setPadding(32,72,32,80);scroll.addView(panel);setContentView(scroll);
        text("Click Automator Pro",28);text("Android tap sequence · v2.0",16);
        text("Accessibility permission lets this app tap the screen at the coordinates you enter. It does not read screen contents. Enable it only if you want to run a sequence.",15);
        button("Open Accessibility settings",v->startActivity(new Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS)));
        points=field("Screen points · one x,y pair per line","points","300,500",false);
        interval=field("Interval between taps (ms)","interval","500",true);
        cycles=field("Number of cycles","cycles","1",true);
        button("Start in three seconds",v->start());button("Stop",v->{if(TapService.active!=null)TapService.active.stop();});
        status=new TextView(this);panel.addView(status);
    }
    void start(){
        try{
            if(TapService.active==null)throw new IllegalArgumentException("Enable Click Automator Pro in Accessibility settings first.");
            String[] rows=points.getText().toString().trim().split("\\n");if(rows.length>200)throw new IllegalArgumentException();
            int[][] xy=new int[rows.length][2];
            for(int i=0;i<rows.length;i++){String[] p=rows[i].split(",");if(p.length!=2)throw new IllegalArgumentException();
                for(int j=0;j<2;j++){xy[i][j]=Integer.parseInt(p[j].trim());if(xy[i][j]<0)throw new IllegalArgumentException();}}
            int ms=Integer.parseInt(interval.getText().toString()),n=Integer.parseInt(cycles.getText().toString());
            if(ms<50||ms>86400000||n<1||n>10000)throw new IllegalArgumentException();
            getPreferences(0).edit().putString("points",points.getText().toString()).putString("interval",""+ms).putString("cycles",""+n).apply();
            TapService.active.begin(xy,ms,n);moveTaskToBack(true);
        }catch(RuntimeException e){status.setText(e instanceof NumberFormatException||e.getMessage()==null?"Use x,y points, 50–86400000 ms and 1–10000 cycles.":e.getMessage());}
    }
}
