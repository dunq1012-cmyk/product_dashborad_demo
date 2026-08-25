import sqlite3
import pandas as pd
import streamlit as st
from datetime import datetime
from streamlit_option_menu import option_menu

st.set_page_config(page_title="Senno产品全生命周期管理后台", layout="wide", page_icon="🦶")

def get_db_connection():
    return sqlite3.connect("product_hub.db")

# ----------------- 1. 登录验证 -----------------
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if not st.session_state["logged_in"]:
    st.title("Senno产品管理 - 后台登录")
    col1, col2 = st.columns([1, 1])
    with col1:
        username = st.text_input("账号")
        password = st.text_input("密码", type="password")
        if st.button("登录", type="primary"):
            if username == "admin" and password == "123456":
                st.session_state["logged_in"] = True
                st.rerun()
            else:
                st.error("账号或密码错误")
    st.stop()

# ----------------- 2. 侧边栏导航 -----------------
with st.sidebar:
    st.title("⚙️ 管理菜单")
    selected_menu = option_menu(
        menu_title=None,
        options=["所有产品首页", "产品单页管理", "客户与出货", "系统设置"],
        icons=["grid", "box", "truck", "gear"],
        default_index=1,
    )
    st.divider()
    if st.button("退出登录"):
        st.session_state["logged_in"] = False
        st.rerun()

# ----------------- 3. 页面：所有产品首页 -----------------
if selected_menu == "所有产品首页":
    st.title("所有产品主索引")
    conn = get_db_connection()
    df_products = pd.read_sql_query("SELECT id, name AS 产品名称, code AS 型号, category AS 品类, lifecycle_status AS 状态, pm_name AS 负责人 FROM products", conn)
    conn.close()

    st.markdown("### 现有产品列表")
    st.dataframe(df_products, use_container_width=True)

# ----------------- 4. 页面：产品单页管理 -----------------
elif selected_menu == "产品单页管理":
    conn = get_db_connection()
    products_list = pd.read_sql_query("SELECT id, name FROM products", conn)
    
    selected_prod_name = st.selectbox("请选择要查看的产品：", products_list["name"].tolist())
    prod_id = int(products_list[products_list["name"] == selected_prod_name]["id"].values[0])

    st.title(f"📦 {selected_prod_name} 详情看板")
    st.caption("💡 说明：PM 已定义各维度框架。请各模块负责人双击单元格补充细节，修改后点击下方【保存修改】即可。")

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "基础配置", 
        "能力与参数库", 
        "版本迭代", 
        "改版测试记录", 
        "反馈与 Issues"
    ])

    # --- Tab 1: 基础配置维度表 ---
    with tab1:
        st.subheader("📋 基础配置框架 (硬件 / 软件 / 通信 / 数据接口)")
        df_base = pd.read_sql_query(
            f"SELECT id, module_type, spec_name, version_code, description, maintainer FROM product_base_info WHERE product_id = {prod_id}",
            conn
        )
        
        edited_base = st.data_editor(
            df_base,
            num_rows="dynamic",
            column_config={
                "id": st.column_config.NumberColumn("ID", disabled=True),
                "module_type": st.column_config.TextColumn("管控维度 / 模块类型", required=True),
                "spec_name": "硬件规格 / 软件名称",
                "version_code": "版本号 / 型号代码",
                "description": "详细参数 / 配置说明",
                "maintainer": "责任人"
            },
            hide_index=True,
            use_container_width=True,
            key="editor_base"
        )
        
        if st.button("💾 保存基础配置更改", type="primary"):
            cursor = conn.cursor()
            cursor.execute(f"DELETE FROM product_base_info WHERE product_id = {prod_id}")
            for _, row in edited_base.iterrows():
                if pd.notna(row["module_type"]) and str(row["module_type"]).strip() != "":
                    cursor.execute(
                        "INSERT INTO product_base_info (product_id, module_type, spec_name, version_code, description, maintainer) VALUES (?, ?, ?, ?, ?, ?)",
                        (prod_id, str(row["module_type"]), str(row["spec_name"]), str(row["version_code"]), str(row["description"]), str(row["maintainer"]))
                    )
            conn.commit()
            st.success("基础配置表已更新！")
            st.rerun()

    # --- Tab 2: 参数知识库维度表 ---
    with tab2:
        st.subheader("能力与参数知识库 (采集 -> 算法 -> 报告)")
        df_know = pd.read_sql_query(
            f"SELECT id, collect_item, algorithm, report_metric, unit, clinical_meaning, maintainer FROM product_knowledge WHERE product_id = {prod_id}",
            conn
        )
        
        edited_know = st.data_editor(
            df_know,
            num_rows="dynamic",
            column_config={
                "id": st.column_config.NumberColumn("ID", disabled=True),
                "collect_item": "采集项 (传感器/输入)",
                "algorithm": "对应算法 / 处理逻辑",
                "report_metric": "输出报告参数",
                "unit": "物理单位",
                "clinical_meaning": "临床解释 / 业务意义",
                "maintainer": "维护人"
            },
            hide_index=True,
            use_container_width=True,
            key="editor_know"
        )
        
        if st.button("💾 保存知识库更改", type="primary"):
            cursor = conn.cursor()
            cursor.execute(f"DELETE FROM product_knowledge WHERE product_id = {prod_id}")
            for _, row in edited_know.iterrows():
                if pd.notna(row["collect_item"]) and str(row["collect_item"]).strip() != "":
                    cursor.execute(
                        "INSERT INTO product_knowledge (product_id, collect_item, algorithm, report_metric, unit, clinical_meaning, maintainer) VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (prod_id, str(row["collect_item"]), str(row["algorithm"]), str(row["report_metric"]), str(row["unit"]), str(row["clinical_meaning"]), str(row["maintainer"]))
                    )
            conn.commit()
            st.success("知识库更改已保存！")
            st.rerun()

    # --- Tab 3: 版本迭代维度表 ---
    with tab3:
        st.subheader("版本迭代履历 (变更评估框架)")
        df_ver = pd.read_sql_query(
            f"SELECT id, version_number, release_date, change_scope, hw_compat, sw_compat, owner FROM product_versions WHERE product_id = {prod_id}",
            conn
        )
        
        edited_ver = st.data_editor(
            df_ver,
            num_rows="dynamic",
            column_config={
                "id": st.column_config.NumberColumn("ID", disabled=True),
                "version_number": "版本号",
                "release_date": st.column_config.DateColumn("发布日期"),
                "change_scope": "变更影响范围说明",
                "hw_compat": "硬件兼容性",
                "sw_compat": "软件兼容性",
                "owner": "发布负责人"
            },
            hide_index=True,
            use_container_width=True,
            key="editor_ver"
        )
        
        if st.button("💾 保存版本履历", type="primary"):
            cursor = conn.cursor()
            cursor.execute(f"DELETE FROM product_versions WHERE product_id = {prod_id}")
            for _, row in edited_ver.iterrows():
                if pd.notna(row["version_number"]) and str(row["version_number"]).strip() != "":
                    cursor.execute(
                        "INSERT INTO product_versions (product_id, version_number, release_date, change_scope, hw_compat, sw_compat, owner) VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (prod_id, str(row["version_number"]), str(row["release_date"]), str(row["change_scope"]), str(row["hw_compat"]), str(row["sw_compat"]), str(row["owner"]))
                    )
            conn.commit()
            st.success("版本履历更新成功！")
            st.rerun()

    # --- Tab 4: 改版测试记录维度表 ---
    with tab4:
        st.subheader("🧪 改版后测试与准出验证")
        df_tests = pd.read_sql_query(
            f"SELECT id, test_type, test_scope, result, metric_diff, tester, test_date FROM product_tests WHERE product_id = {prod_id}",
            conn
        )
        
        edited_tests = st.data_editor(
            df_tests,
            num_rows="dynamic",
            column_config={
                "id": st.column_config.NumberColumn("ID", disabled=True),
                "test_type": st.column_config.SelectboxColumn("测试维度/类型", options=["硬件适配测试", "软件/UI测试", "算法精度验证", "报告渲染测试"], required=True),
                "test_scope": "测试样本 / 范围",
                "result": st.column_config.SelectboxColumn("测试结论", options=["PASS", "FAIL", "带风险通过"], required=True),
                "metric_diff": "改版前后数据偏差说明",
                "tester": "测试员",
                "test_date": st.column_config.DateColumn("测试日期")
            },
            hide_index=True,
            use_container_width=True,
            key="editor_tests"
        )
        
        if st.button("💾 保存测试记录", type="primary"):
            cursor = conn.cursor()
            cursor.execute(f"DELETE FROM product_tests WHERE product_id = {prod_id}")
            for _, row in edited_tests.iterrows():
                if pd.notna(row["test_type"]) and str(row["test_type"]).strip() != "":
                    cursor.execute(
                        "INSERT INTO product_tests (product_id, test_type, test_scope, result, metric_diff, tester, test_date) VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (prod_id, str(row["test_type"]), str(row["test_scope"]), str(row["result"]), str(row["metric_diff"]), str(row["tester"]), str(row["test_date"]))
                    )
            conn.commit()
            st.success("测试记录更新成功！")
            st.rerun()

    # --- Tab 5: 反馈与 Issues 全维度表  ---
    with tab5:
        st.subheader("🐞 客户反馈与 Issues 追踪维度表")
        st.caption("提示：直接双击录入新的客户反馈或故障卡片，支持设置故障模块和解决状态。")

        df_issues = pd.read_sql_query(
            f"SELECT id, feedback_date, customer_name, fault_module, issue_description, root_cause, status, owner FROM product_issues WHERE product_id = {prod_id}",
            conn
        )

        edited_issues = st.data_editor(
            df_issues,
            num_rows="dynamic",
            column_config={
                "id": st.column_config.NumberColumn("ID", disabled=True),
                "feedback_date": st.column_config.DateColumn("反馈日期"),
                "customer_name": "客户名称 / 机构",
                "fault_module": st.column_config.SelectboxColumn("故障/涉及模块", options=["硬件/传感器", "通信/蓝牙", "上位机软件", "算法/计算", "报告渲染", "其他需求"], required=True),
                "issue_description": "现象描述 / 原始需求",
                "root_cause": "根因分析 / 处理方案",
                "status": st.column_config.SelectboxColumn("解决进度", options=["🟡待处理", "🔵处理中", "🟢已解决", "⚪暂不处理"], required=True),
                "owner": "责任人"
            },
            hide_index=True,
            use_container_width=True,
            key="editor_issues"
        )

        if st.button("💾 保存 Issues 列表", type="primary"):
            cursor = conn.cursor()
            cursor.execute(f"DELETE FROM product_issues WHERE product_id = {prod_id}")
            for _, row in edited_issues.iterrows():
                if pd.notna(row["customer_name"]) and str(row["customer_name"]).strip() != "":
                    fb_date = str(row["feedback_date"]) if pd.notna(row["feedback_date"]) else datetime.now().strftime("%Y-%m-%d")
                    cursor.execute(
                        "INSERT INTO product_issues (product_id, feedback_date, customer_name, fault_module, issue_description, root_cause, status, owner) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                        (prod_id, fb_date, str(row["customer_name"]), str(row["fault_module"]), str(row["issue_description"]), str(row["root_cause"]), str(row["status"]), str(row["owner"]))
                    )
            conn.commit()
            st.success("Issues 列表更新成功！")
            st.rerun()

    conn.close()

else:
    st.title("🚧 模块建设中...")