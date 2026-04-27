import sys
import subprocess

# ลองนำเข้าแพ็กเกจ ถ้ายังไม่มีให้ติดตั้งอัตโนมัติ
try:
    import google.generativeai as genai
except ImportError:
    print("กำลังติดตั้งแพ็กเกจ google-generativeai อัตโนมัติ... กรุณารอสักครู่ (อาจใช้เวลา 1-2 นาที)")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "google-generativeai"])
    import google.generativeai as genai

import streamlit as st
import pandas as pd
import plotly.express as px

# ใช้ @st.cache_data เพื่อให้ Streamlit เก็บผลลัพธ์ของฟังก์ชันนี้ไว้ใน cache
# จะช่วยให้ไม่ต้องโหลดและประมวลผลข้อมูลใหม่ทุกครั้งที่มีการเปลี่ยนแปลงในแอป
# @st.cache_data  <-- ใส่ # ปิดไว้ เพื่อบังคับให้อ่านไฟล์ใหม่ทุกครั้งที่รีเฟรชหน้าเว็บ
def load_and_clean_data(file_path: str) -> pd.DataFrame:
    """
    อ่านและทำความสะอาดข้อมูลจากไฟล์ Excel
    """
    try:
        # อ่านข้อมูลจากไฟล์ Excel
        df = pd.read_excel(file_path)
        
        # ตรวจสอบว่ามีข้อมูลหรือไม่
        if df.empty:
            st.warning("คำเตือน: ไม่พบข้อมูลในไฟล์นี้")
            return pd.DataFrame() # คืนค่า DataFrame ว่างเปล่า
            
        # ลบแถวที่ข้อมูลว่างเปล่า (Missing values) ทั้งหมดออก
        df_cleaned = df.dropna(how='all')
        
        return df_cleaned
        
    except FileNotFoundError:
        st.error(f"ข้อผิดพลาด: ไม่พบไฟล์ '{file_path}' กรุณาตรวจสอบให้แน่ใจว่าชื่อไฟล์และตำแหน่งถูกต้อง")
        return pd.DataFrame()
    except Exception as e:
        st.error(f"เกิดข้อผิดพลาดในการอ่านไฟล์: {e}")
        return pd.DataFrame()

def main():
    # ตั้งค่าหน้าจอ Streamlit ให้ใช้ความกว้างเต็มหน้าจอ
    st.set_page_config(layout="wide", page_title="แดชบอร์ดข้อมูลผู้ป่วยวัณโรค")
    
    # ชุดสีโทนสบายตาและสวยงาม (Relaxing & Beautiful Palette)
    relaxing_colors = ['#7FB3D5', '#97C1A9', '#F4D03F', '#F1948A', '#BB8FCE', '#73C6B6', '#E59866', '#85C1E9', '#D7BDE2']

    st.title("📊 แดชบอร์ดข้อมูลผู้ป่วยวัณโรค")
    st.markdown("---") # เพิ่มเส้นคั่น

    EXCEL_FILE = "hiv-ckan.xlsx"
    hiv_data = load_and_clean_data(EXCEL_FILE)

    # ถ้าโหลดข้อมูลไม่ได้ ให้หยุดการทำงานของแอป
    if hiv_data.empty:
        st.stop()

    # --- ส่วนเพิ่มใหม่: การ์ดสรุปข้อมูล (KPI Metrics) ---
    st.markdown("### 📌 สรุปข้อมูลสำคัญ (Key Metrics)")
    kpi1, kpi2, kpi3 = st.columns(3)
    kpi1.metric("👥 ผู้ป่วยทั้งหมด (คน)", f"{hiv_data.shape[0]:,}")
    
    top_right = hiv_data['rights'].value_counts().index[0] if 'rights' in hiv_data.columns else "-"
    kpi2.metric("🏥 สิทธิ์การรักษาหลัก", top_right)
    
    last_col_name = hiv_data.columns[-1] # ดึงชื่อคอลัมน์สุดท้ายมาใช้งาน
    top_nation = hiv_data[last_col_name].value_counts().index[0] if not hiv_data.empty else "-"
    kpi3.metric("🌍 สัญชาติส่วนใหญ่", top_nation)
    st.markdown("---")

    # ย้ายตารางข้อมูลตัวอย่างไปไว้ใน Expander (พับเก็บได้เพื่อความสะอาดตา)
    with st.expander("📂 ดูตัวอย่างข้อมูลตารางดิบ (Data Preview)"):
        st.write(f"พบข้อมูลผู้ป่วยจำนวน **{hiv_data.shape[0]}** แถว และ **{hiv_data.shape[1]}** คอลัมน์")
        st.dataframe(hiv_data.head(), width="stretch")

    # --- ส่วนที่ 1: การวิเคราะห์สิทธิ์การรักษา ---
    st.header("🏥 การวิเคราะห์สิทธิ์การรักษา")
    rights_column = 'rights' # ชื่อคอลัมน์สิทธิ์การรักษา
    if rights_column in hiv_data.columns:
        rights_counts = hiv_data[rights_column].value_counts().reset_index()
        rights_counts.columns = ['สิทธิ์การรักษา', 'จำนวนผู้ป่วย']
        
        # เปลี่ยนเป็นกราฟ Treemap (สี่เหลี่ยมตามสัดส่วน) เพื่อความหลากหลาย
        fig_rights = px.treemap(rights_counts, path=['สิทธิ์การรักษา'], values='จำนวนผู้ป่วย',
                                title='สัดส่วนสิทธิ์การรักษาที่ผู้ป่วยใช้ (Treemap)',
                                color='จำนวนผู้ป่วย',
                                color_continuous_scale=px.colors.sequential.Blues) # โทนสีฟ้า สบายตา
        fig_rights.update_traces(textinfo="label+value+percent root")
        fig_rights.update_layout(margin=dict(t=50, l=10, r=10, b=10))
        st.plotly_chart(fig_rights, width="stretch") # แสดงกราฟ
        
        most_common_right = rights_counts.iloc[0]['สิทธิ์การรักษา']
        st.info(f"👉 สรุป: ผู้ป่วยส่วนใหญ่ใช้สิทธิ์ **{most_common_right}** (จำนวน {rights_counts.iloc[0]['จำนวนผู้ป่วย']} คน)")
    else:
        st.warning(f"⚠︎ ไม่พบคอลัมน์ '{rights_column}' ในข้อมูล กรุณาตรวจสอบชื่อคอลัมน์")
    st.markdown("---")

    # --- ส่วนเพิ่มใหม่: การวิเคราะห์ช่วงอายุ ---
    st.header("🎂 การวิเคราะห์ช่วงอายุ")
    age_column = 'age' # << หากคอลัมน์อายุของคุณชื่ออื่น ให้แก้ตรงนี้
    if age_column in hiv_data.columns and pd.api.types.is_numeric_dtype(hiv_data[age_column]):
        # กำหนดช่วงอายุและป้ายกำกับ
        bins = [0, 20, 30, 40, 50, 60, 120] # แบ่งกลุ่มเป็น 0-19, 20-29, ...
        labels = ['0-19', '20-29', '30-39', '40-49', '50-59', '60+']
        
        # สร้างคอลัมน์ใหม่สำหรับกลุ่มอายุ
        age_df = hiv_data.copy()
        age_df['age_group'] = pd.cut(age_df[age_column], bins=bins, labels=labels, right=False)
        
        # นับจำนวนผู้ป่วยในแต่ละกลุ่มและเรียงตามลำดับช่วงอายุ
        age_group_counts = age_df['age_group'].value_counts().sort_index().reset_index()
        age_group_counts.columns = ['ช่วงอายุ', 'จำนวนผู้ป่วย']
        
        # สร้างกราฟแท่ง
        fig_age = px.bar(age_group_counts, x='ช่วงอายุ', y='จำนวนผู้ป่วย',
                         title='จำนวนผู้ป่วยแยกตามช่วงอายุ (กราฟแท่งแนวตั้ง)',
                         color='ช่วงอายุ',
                         color_discrete_sequence=relaxing_colors,
                         template='plotly_white',
                         labels={'ช่วงอายุ': 'ช่วงอายุ (ปี)', 'จำนวนผู้ป่วย': 'จำนวนผู้ป่วย (คน)'},
                         text='จำนวนผู้ป่วย')
        fig_age.update_traces(texttemplate='%{text}', textposition='outside')
        st.plotly_chart(fig_age, width="stretch")
        
        most_common_age_group = age_group_counts.sort_values(by='จำนวนผู้ป่วย', ascending=False).iloc[0]
        st.info(f"👉 สรุป: ผู้ป่วยส่วนใหญ่อยู่ในช่วงอายุ **{most_common_age_group['ช่วงอายุ']}** (จำนวน {most_common_age_group['จำนวนผู้ป่วย']:,} คน)")
    else:
        st.warning(f"⚠︎ ไม่พบคอลัมน์ '{age_column}' ที่เป็นตัวเลขในข้อมูล หากต้องการวิเคราะห์ช่วงอายุ กรุณาตรวจสอบไฟล์ Excel ของคุณ")
    st.markdown("---")

    # --- ส่วนที่ 2 และ 3: การวิเคราะห์สัญชาติและเพศ (จัดให้อยู่คู่กัน ซ้าย-ขวา) ---
    st.header("🌍 ข้อมูลประชากรศาสตร์ (สัญชาติและเพศ)")
    col_nation, col_sex = st.columns(2) # แบ่งครึ่งหน้าจอ

    with col_nation:
        nation_column = hiv_data.columns[-1] # ใช้ข้อมูลจากคอลัมน์สุดท้าย
        if nation_column in hiv_data.columns:
            nation_counts = hiv_data[nation_column].value_counts().reset_index()
            nation_counts.columns = ['สัญชาติ', 'จำนวนผู้ป่วย']
            
            # เปลี่ยนเป็นกราฟแท่งแนวนอน (Horizontal Bar)
            nation_counts_sorted = nation_counts.sort_values('จำนวนผู้ป่วย', ascending=True)
            fig_nation = px.bar(nation_counts_sorted, x='จำนวนผู้ป่วย', y='สัญชาติ', orientation='h',
                                title=f'จำนวนผู้ป่วยแยกตามสัญชาติ (ข้อมูลจากคอลัมน์: {nation_column})',
                                color='สัญชาติ',
                                color_discrete_sequence=relaxing_colors,
                                template='plotly_white', text='จำนวนผู้ป่วย') 
            
            # ปรับแต่งรูปแบบข้อความ (Hover) เพื่อเอาเครื่องหมาย = ออก
            fig_nation.update_traces(texttemplate='%{x}', textposition='outside', 
                                     hovertemplate='<b>สัญชาติ: %{y}</b><br>จำนวน: %{x} คน<extra></extra>')
            fig_nation.update_layout(showlegend=False, xaxis_title=None, yaxis_title=None) # ซ่อนชื่อแกนให้ดูสะอาดขึ้น
            st.plotly_chart(fig_nation, width="stretch")
            
            most_common_nation = nation_counts.iloc[0]['สัญชาติ']
            st.info(f"👉 สรุป: สัญชาติส่วนใหญ่คือ **{most_common_nation}** (จำนวน {nation_counts.iloc[0]['จำนวนผู้ป่วย']:,} คน)")
        else:
            st.warning(f"⚠︎ ไม่พบคอลัมน์ '{nation_column}'")
            
    with col_sex:
        sex_column = 'sex'
        if sex_column in hiv_data.columns:
            sex_counts = hiv_data[sex_column].value_counts().reset_index()
            sex_counts.columns = ['เพศ', 'จำนวนผู้ป่วย']
            
            # เปลี่ยนเป็นกราฟวงกลมแบบทึบ (Pie Chart)
            fig_sex = px.pie(sex_counts, values='จำนวนผู้ป่วย', names='เพศ', 
                             title='สัดส่วนเพศของผู้ป่วย (กราฟวงกลมทึบ)', hole=0,
                             color_discrete_sequence=relaxing_colors,
                             template='plotly_white')
            fig_sex.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig_sex, width="stretch")
            
            most_common_sex = sex_counts.iloc[0]['เพศ']
            st.info(f"👉 สรุป: เพศส่วนใหญ่คือ **{most_common_sex}** (จำนวน {sex_counts.iloc[0]['จำนวนผู้ป่วย']:,} คน)")
        else:
            st.warning(f"⚠︎ ไม่พบคอลัมน์ '{sex_column}'")
            
    st.markdown("---")

    # --- การวิเคราะห์ความเสี่ยงและสาเหตุ ---
    st.header("⚠️ การวิเคราะห์กลุ่มเสี่ยงและสาเหตุการติดโรค")
    risk_column = 'risk_group'
    risk_cause_column = 'risk'
    
    col_risk1, col_risk2 = st.columns(2)
    
    with col_risk1:
        if risk_column in hiv_data.columns:
            risk_counts = hiv_data[risk_column].value_counts().reset_index()
            risk_counts.columns = ['กลุ่มเสี่ยง', 'จำนวนผู้ป่วย']
            
            risk_counts_sorted = risk_counts.sort_values('จำนวนผู้ป่วย', ascending=False)
            fig_risk = px.funnel(risk_counts_sorted, x='จำนวนผู้ป่วย', y='กลุ่มเสี่ยง', 
                                 title='สัดส่วนกลุ่มเสี่ยง (กราฟรูปกรวย)',
                                 color='กลุ่มเสี่ยง',
                                 color_discrete_sequence=relaxing_colors,
                                 template='plotly_white')
            fig_risk.update_layout(showlegend=False)
            st.plotly_chart(fig_risk, width="stretch")
            
            most_common_risk_grp = risk_counts.iloc[0]['กลุ่มเสี่ยง']
            st.info(f"👉 สรุป: กลุ่มเสี่ยงหลักคือ **{most_common_risk_grp}** (จำนวน {risk_counts.iloc[0]['จำนวนผู้ป่วย']:,} คน)")
        else:
            st.warning(f"⚠︎ ไม่พบคอลัมน์ '{risk_column}'")

    with col_risk2:
        if risk_cause_column in hiv_data.columns:
            risk_cause_counts = hiv_data[risk_cause_column].value_counts().reset_index()
            risk_cause_counts.columns = ['สาเหตุ', 'จำนวนผู้ป่วย']
            
            risk_cause_counts_sorted = risk_cause_counts.sort_values('จำนวนผู้ป่วย', ascending=True)
            fig_risk_cause = px.bar(risk_cause_counts_sorted, x='จำนวนผู้ป่วย', y='สาเหตุ', orientation='h',
                                    title='สาเหตุความเสี่ยงในการติดโรค (กราฟแท่งแนวนอน)',
                                    color='สาเหตุ',
                                    color_discrete_sequence=relaxing_colors,
                                    template='plotly_white', text='จำนวนผู้ป่วย')
            fig_risk_cause.update_traces(texttemplate='%{text}', textposition='outside')
            fig_risk_cause.update_layout(showlegend=False)
            st.plotly_chart(fig_risk_cause, width="stretch")
            
            most_common_cause = risk_cause_counts.iloc[0]['สาเหตุ']
            st.info(f"👉 สรุป: สาเหตุหลักคือ **{most_common_cause}** (จำนวน {risk_cause_counts.iloc[0]['จำนวนผู้ป่วย']:,} คน)")
        else:
            st.warning(f"⚠︎ ไม่พบคอลัมน์ '{risk_cause_column}'")
            
    if risk_column in hiv_data.columns and risk_cause_column in hiv_data.columns:
        st.subheader("🔗 ความสัมพันธ์ระหว่างกลุ่มเสี่ยงและสาเหตุ")
        risk_combined = hiv_data.dropna(subset=[risk_column, risk_cause_column]).groupby([risk_column, risk_cause_column]).size().reset_index(name='จำนวนผู้ป่วย')
        
        # เปลี่ยนจาก Sunburst เป็น กราฟแท่งซ้อนกัน (Stacked Bar Chart)
        fig_combined = px.bar(risk_combined, x=risk_column, y='จำนวนผู้ป่วย', color=risk_cause_column,
                              title='จำนวนผู้ป่วยแยกตามกลุ่มเสี่ยงและสาเหตุ (กราฟแท่งซ้อนกัน)',
                              labels={risk_column: 'กลุ่มเสี่ยง', risk_cause_column: 'สาเหตุความเสี่ยง', 'จำนวนผู้ป่วย': 'จำนวนผู้ป่วย (คน)'},
                              template='plotly_white', color_discrete_sequence=relaxing_colors)
        st.plotly_chart(fig_combined, width="stretch")
        
        most_common_risk = hiv_data[risk_column].mode()[0] if not hiv_data[risk_column].empty else "-"
        most_common_risk_cause = hiv_data[risk_cause_column].mode()[0] if not hiv_data[risk_cause_column].empty else "-"
        st.info(f"👉 สรุป: ผู้ป่วยส่วนใหญ่อยู่ในกลุ่มเสี่ยง **{most_common_risk}** และมีสาเหตุความเสี่ยงหลักจาก **{most_common_risk_cause}**")

    st.markdown("---")

    # --- ส่วนที่ 4: วิเคราะห์ข้อมูลด้วย AI (Google Gemini) ---
    st.header("🤖 วิเคราะห์ข้อมูลด้วย AI (Google Gemini)")
    st.write("ให้ AI ช่วยสรุปภาพรวมและให้คำแนะนำจากข้อมูลตารางนี้")
    
    api_key = st.text_input("🔑 ใส่ Google Gemini API Key ของคุณที่นี่:", type="password", help="รับ API Key ฟรีได้ที่ https://aistudio.google.com/")
    
    if api_key:
        if st.button("✨ ให้ AI วิเคราะห์ข้อมูล"):
            try:
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel('gemini-2.5-flash') # กลับไปใช้รุ่นใหม่ล่าสุด
                
                # เตรียมข้อมูลสรุปเพื่อส่งให้ AI
                top_sex = hiv_data['sex'].mode()[0] if 'sex' in hiv_data.columns and not hiv_data['sex'].empty else "ไม่ระบุ"
                top_risk = hiv_data['risk_group'].mode()[0] if 'risk_group' in hiv_data.columns and not hiv_data['risk_group'].empty else "ไม่ระบุ"
                
                prompt = f"""
                คุณคือนักวิเคราะห์ข้อมูลสาธารณสุขผู้เชี่ยวชาญ ฉันมีชุดข้อมูลผู้ป่วยจำนวน {hiv_data.shape[0]} คน
                นี่คือข้อมูลสรุปบางส่วน:
                - สิทธิ์การรักษาที่ใช้มากที่สุด: {top_right}
                - สัญชาติที่พบมากที่สุด: {top_nation}
                - เพศที่พบมากที่สุด: {top_sex}
                - กลุ่มเสี่ยงหลัก: {top_risk}
                
                ช่วยวิเคราะห์ภาพรวมของสถานการณ์นี้ และให้คำแนะนำเชิงนโยบายหรือการจัดการสาธารณสุข 
                ขอเป็นภาษาไทยแบบกระชับ อ่านง่าย สรุปเป็นข้อๆ
                """
                
                with st.spinner("กำลังคิดวิเคราะห์... 🧠"):
                    response = model.generate_content(prompt)
                    
                st.success("วิเคราะห์เสร็จสิ้น!")
                st.markdown(response.text)
                
            except Exception as e:
                st.error(f"เกิดข้อผิดพลาดในการรัน AI: {e}")
    else:
        st.info("💡 กรุณาใส่ API Key ของ Google Gemini ก่อนเพื่อใช้งาน (สามารถรับได้ฟรีที่ https://aistudio.google.com/)")

    # --- ดาวน์โหลดข้อมูล ---
    st.subheader("📥 ดาวน์โหลดข้อมูล")
    csv = hiv_data.to_csv(index=False).encode('utf-8-sig') # ใช้ utf-8-sig เพื่อให้เปิดใน Excel ภาษาไทยได้ไม่เพี้ยน
    st.download_button(label="📥 ดาวน์โหลดข้อมูลเป็น CSV", data=csv, file_name="hiv_patient_data.csv", mime="text/csv")
    st.markdown("---")

    st.caption("แดชบอร์ดนี้สร้างขึ้นโดยใช้ข้อมูลจากไฟล์ hiv-ckan.xlsx และ Streamlit")

if __name__ == "__main__":
    from streamlit.runtime.scriptrunner import get_script_run_ctx
    
    # ถ้ารันแบบปกติ (กดปุ่ม Play) ให้สลับไปใช้คำสั่งรันของ Streamlit อัตโนมัติ
    if get_script_run_ctx() is None:
        print("▶ กำลังเปิด Dashboard... (กรุณารอสักครู่ หน้าเว็บจะเปิดขึ้นมาเอง)")
        subprocess.run([sys.executable, "-m", "streamlit", "run", sys.argv[0]])
    else:
        main()