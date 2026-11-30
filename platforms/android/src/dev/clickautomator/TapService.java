package dev.clickautomator.mobile;
import android.accessibilityservice.*;
import android.graphics.Path;
import android.graphics.PixelFormat;
import android.os.Handler;
import android.os.Looper;
import android.view.*;
import android.view.accessibility.AccessibilityEvent;
import android.widget.Button;

public class TapService extends AccessibilityService {
    static TapService active;
    final Handler timer=new Handler(Looper.getMainLooper());
    WindowManager wm;Button badge;int generation;
    protected void onServiceConnected(){active=this;wm=(WindowManager)getSystemService(WINDOW_SERVICE);}
    public void onAccessibilityEvent(AccessibilityEvent e){}
    public void onInterrupt(){stop();}
    public void onDestroy(){stop();active=null;super.onDestroy();}
    void stop(){generation++;timer.removeCallbacksAndMessages(null);if(badge!=null){wm.removeView(badge);badge=null;}}
    void begin(int[][] points,int ms,int cycles){
        stop();int id=generation;
        badge=new Button(this);badge.setText("Stop taps");badge.setOnClickListener(v->stop());
        WindowManager.LayoutParams l=new WindowManager.LayoutParams(-2,-2,WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE,PixelFormat.TRANSLUCENT);
        l.gravity=Gravity.TOP|Gravity.END;wm.addView(badge,l);
        timer.postDelayed(()->tap(id,points,ms,cycles,0),3000);
    }
    void tap(int id,int[][] pts,int ms,int cycles,int i){
        if(id!=generation)return;if(i>=pts.length*cycles){stop();return;}
        int[] p=pts[i%pts.length];Path path=new Path();path.moveTo(p[0],p[1]);
        GestureDescription g=new GestureDescription.Builder().addStroke(new GestureDescription.StrokeDescription(path,0,40)).build();
        boolean ok=dispatchGesture(g,new GestureResultCallback(){
            public void onCompleted(GestureDescription d){if(id==generation)timer.postDelayed(()->tap(id,pts,ms,cycles,i+1),ms);}
            public void onCancelled(GestureDescription d){if(id==generation)stop();}
        },timer);if(!ok)stop();
    }
}
