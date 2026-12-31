package com.sabkhelo.ledger;

import android.app.Activity;
import android.app.AlertDialog;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.text.InputType;
import android.view.Gravity;
import android.view.View;
import android.widget.*;
import org.json.JSONArray;
import org.json.JSONObject;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

public class MainActivity extends Activity {
    private final int navy = Color.rgb(20, 49, 87);
    private final int blue = Color.rgb(31, 105, 178);
    private final int pale = Color.rgb(239, 246, 253);
    private final int green = Color.rgb(24, 139, 91);
    private LinearLayout root, list;
    private EditText titleInput, amountInput;
    private Spinner typeSpinner;
    private TextView totalText, countText, emptyText;
    private JSONArray entries;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(Color.rgb(9, 57, 91));
        getWindow().setNavigationBarColor(Color.rgb(9, 57, 91));
        load();
        render();
    }

    private void load() {
        try { entries = new JSONArray(getSharedPreferences("ledger", MODE_PRIVATE).getString("entries", "[]")); }
        catch (Exception e) { entries = new JSONArray(); }
    }
    private void persist() {
        getSharedPreferences("ledger", MODE_PRIVATE).edit().putString("entries", entries.toString()).apply();
    }
    private GradientDrawable bg(int color, int radius) {
        GradientDrawable d = new GradientDrawable(); d.setColor(color); d.setCornerRadius(radius); return d;
    }
    private TextView text(String value, int size, int color, boolean bold) {
        TextView t = new TextView(this); t.setText(value); t.setTextSize(size); t.setTextColor(color);
        if (bold) t.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        return t;
    }
    private LinearLayout column() {
        LinearLayout l = new LinearLayout(this); l.setOrientation(LinearLayout.VERTICAL); return l;
    }
    private LinearLayout.LayoutParams lp(int w, int h) { return new LinearLayout.LayoutParams(w, h); }
    private void pad(View v, int p) { v.setPadding(p,p,p,p); }
    private void render() {
        root = column(); root.setBackgroundColor(pale); setContentView(root);
        ScrollView scroll = new ScrollView(this); root.addView(scroll, new LinearLayout.LayoutParams(-1,0,1));
        LinearLayout body = column(); pad(body,18); scroll.addView(body);

        LinearLayout header = column(); header.setBackground(bg(navy,28)); pad(header,20);
        TextView brand = text("SAB KHELO",13,Color.rgb(167,211,255),true);
        TextView heading = text("Personal Ledger",25,Color.WHITE,true);
        TextView sub = text("आपका निजी हिसाब-किताब",14,Color.rgb(224,238,255),false);
        header.addView(brand); header.addView(heading); header.addView(sub);
        body.addView(header, lp(-1,-2));

        LinearLayout summary = new LinearLayout(this); summary.setOrientation(LinearLayout.HORIZONTAL);
        summary.setPadding(0,16,0,16);
        LinearLayout totalCard = column(); pad(totalCard,16); totalCard.setBackground(bg(Color.WHITE,20));
        totalCard.addView(text("कुल दर्ज रकम",13,Color.GRAY,false));
        totalText = text("₹0",26,navy,true); totalCard.addView(totalText);
        countText = text("0 रिकॉर्ड",13,Color.GRAY,false); totalCard.addView(countText);
        summary.addView(totalCard,new LinearLayout.LayoutParams(-1,-2)); body.addView(summary);

        LinearLayout form = column(); pad(form,16); form.setBackground(bg(Color.WHITE,20));
        form.addView(text("नया रिकॉर्ड जोड़ें",19,navy,true));
        titleInput = new EditText(this); titleInput.setSingleLine(true); titleInput.setHint("विवरण लिखें (जैसे: घर का खर्च)");
        titleInput.setTextSize(15); titleInput.setBackground(bg(pale,12)); pad(titleInput,12);
        LinearLayout.LayoutParams field = lp(-1,-2); field.topMargin=12; form.addView(titleInput,field);
        amountInput = new EditText(this); amountInput.setSingleLine(true); amountInput.setInputType(InputType.TYPE_CLASS_NUMBER | InputType.TYPE_NUMBER_FLAG_DECIMAL);
        amountInput.setHint("रकम (₹)"); amountInput.setTextSize(15); amountInput.setBackground(bg(pale,12)); pad(amountInput,12);
        field = lp(-1,-2); field.topMargin=8; form.addView(amountInput,field);
        typeSpinner = new Spinner(this);
        String[] types = {"जमा / प्राप्त", "खर्च / भुगतान"};
        typeSpinner.setAdapter(new ArrayAdapter<String>(this, android.R.layout.simple_spinner_dropdown_item, types));
        field=lp(-1,-2); field.topMargin=8; form.addView(typeSpinner,field);
        Button save = button("रिकॉर्ड सेव करें",green); field=lp(-1,52); field.topMargin=12; form.addView(save,field);
        save.setOnClickListener(v -> addEntry());
        field=lp(-1,-2); field.topMargin=14; body.addView(form,field);

        LinearLayout historyHead = new LinearLayout(this); historyHead.setGravity(Gravity.CENTER_VERTICAL); historyHead.setPadding(2,20,2,10);
        historyHead.addView(text("हाल के रिकॉर्ड",19,navy,true),new LinearLayout.LayoutParams(0,-2,1));
        Button clear = button("साफ करें",Color.rgb(196,62,62)); clear.setTextSize(12);
        historyHead.addView(clear,lp(100,40)); clear.setOnClickListener(v -> confirmClear());
        body.addView(historyHead);
        list = column(); body.addView(list);
        refresh();
        TextView foot = text("डेटा इसी फोन में सेव रहता है।",12,Color.GRAY,false);
        foot.setGravity(Gravity.CENTER); pad(foot,18); body.addView(foot);
    }
    private Button button(String label, int color) {
        Button b = new Button(this); b.setText(label); b.setTextColor(Color.WHITE); b.setTextSize(15);
        b.setAllCaps(false); b.setTypeface(Typeface.DEFAULT,Typeface.BOLD); b.setBackground(bg(color,14)); return b;
    }
    private void addEntry() {
        String title = titleInput.getText().toString().trim();
        String amount = amountInput.getText().toString().trim();
        if (title.isEmpty()) { titleInput.setError("विवरण लिखें"); return; }
        if (amount.isEmpty()) { amountInput.setError("रकम लिखें"); return; }
        try {
            JSONObject item = new JSONObject();
            item.put("title",title); item.put("amount",Double.parseDouble(amount));
            item.put("type",typeSpinner.getSelectedItemPosition());
            item.put("date",new SimpleDateFormat("dd MMM yyyy, hh:mm a",Locale.getDefault()).format(new Date()));
            JSONArray next = new JSONArray(); next.put(item);
            for(int i=0;i<entries.length();i++) next.put(entries.getJSONObject(i));
            entries=next; persist(); titleInput.setText(""); amountInput.setText(""); refresh();
            Toast.makeText(this,"रिकॉर्ड सेव हो गया",Toast.LENGTH_SHORT).show();
        } catch(Exception e) { amountInput.setError("सही रकम लिखें"); }
    }
    private void refresh() {
        if (list == null) return;
        list.removeAllViews(); double total=0;
        for(int i=0;i<entries.length();i++) {
            try { JSONObject x=entries.getJSONObject(i); double a=x.optDouble("amount");
                total += (x.optInt("type")==0 ? a : -a);
                LinearLayout card=column(); pad(card,14); card.setBackground(bg(Color.WHITE,16));
                LinearLayout row=new LinearLayout(this); row.setGravity(Gravity.CENTER_VERTICAL);
                LinearLayout info=column(); info.addView(text(x.optString("title"),16,navy,true));
                info.addView(text(x.optString("date"),11,Color.GRAY,false));
                row.addView(info,new LinearLayout.LayoutParams(0,-2,1));
                LinearLayout right=column(); right.setGravity(Gravity.RIGHT);
                right.addView(text((x.optInt("type")==0?"+ ":"− ")+"₹"+money(a),16,x.optInt("type")==0?green:Color.rgb(196,62,62),true));
                Button del=button("हटाएँ",Color.rgb(225,235,245)); del.setTextColor(navy); del.setTextSize(11);
                right.addView(del,lp(76,36)); final int index=i; del.setOnClickListener(v -> deleteEntry(index));
                row.addView(right); card.addView(row);
                LinearLayout.LayoutParams cp=lp(-1,-2); cp.bottomMargin=9; list.addView(card,cp);
            } catch(Exception ignored) {}
        }
        totalText.setText("₹"+money(total)); countText.setText(entries.length()+" रिकॉर्ड");
        if(entries.length()==0) {
            TextView empty=text("अभी कोई रिकॉर्ड नहीं है। ऊपर से पहला रिकॉर्ड जोड़ें।",14,Color.GRAY,false);
            empty.setGravity(Gravity.CENTER); pad(empty,28); empty.setBackground(bg(Color.WHITE,16)); list.addView(empty);
        }
    }
    private String money(double n) { return String.format(Locale.getDefault(),"%.2f",n).replaceAll("\\.00$",""); }
    private void deleteEntry(int index) {
        try { JSONArray next=new JSONArray(); for(int i=0;i<entries.length();i++) if(i!=index) next.put(entries.get(i));
            entries=next; persist(); refresh(); } catch(Exception ignored) {}
    }
    private void confirmClear() {
        new AlertDialog.Builder(this).setTitle("सभी रिकॉर्ड हटाएँ?")
            .setMessage("यह कार्रवाई वापस नहीं होगी।")
            .setNegativeButton("रहने दें",null).setPositiveButton("हटाएँ",(d,w)->{entries=new JSONArray();persist();refresh();}).show();
    }
}
