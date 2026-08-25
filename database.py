import sqlite3

def init_db():
    conn = sqlite3.connect("product_hub.db")
    cursor = conn.cursor()

    # 1. 产品主表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        code TEXT NOT NULL,
        category TEXT NOT NULL,
        lifecycle_status TEXT NOT NULL,
        pm_name TEXT NOT NULL
    )
    ''')

    # 2. 基础信息表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS product_base_info (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER,
        module_type TEXT NOT NULL,
        spec_name TEXT,
        version_code TEXT,
        description TEXT,
        maintainer TEXT,
        FOREIGN KEY (product_id) REFERENCES products (id)
    )
    ''')

    # 3. 能力与参数知识库表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS product_knowledge (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER,
        collect_item TEXT,
        algorithm TEXT,
        report_metric TEXT,
        unit TEXT,
        clinical_meaning TEXT,
        maintainer TEXT,
        FOREIGN KEY (product_id) REFERENCES products (id)
    )
    ''')

    # 4. 版本迭代履历表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS product_versions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER,
        version_number TEXT,
        release_date TEXT,
        change_scope TEXT,
        hw_compat TEXT,
        sw_compat TEXT,
        owner TEXT,
        FOREIGN KEY (product_id) REFERENCES products (id)
    )
    ''')

    # 5. 改版测试记录表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS product_tests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER,
        test_type TEXT,
        test_scope TEXT,
        result TEXT,
        metric_diff TEXT,
        tester TEXT,
        test_date TEXT,
        FOREIGN KEY (product_id) REFERENCES products (id)
    )
    ''')

    # 6. 反馈与 Issues 追踪表 (全新增加)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS product_issues (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER,
        feedback_date TEXT,         -- 反馈日期
        customer_name TEXT,         -- 客户名称/机构
        fault_module TEXT,          -- 涉及模块 (硬件/软件/算法/报告)
        issue_description TEXT,     -- 故障现象/需求描述
        root_cause TEXT,            -- 根因分析
        status TEXT,                -- 解决进度 (待处理/处理中/已解决/暂不处理)
        owner TEXT,                 -- 责任人
        FOREIGN KEY (product_id) REFERENCES products (id)
    )
    ''')

    # 插入预设数据
    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO products (name, code, category, lifecycle_status, pm_name) VALUES ('SennoFeet', 'SF-01', '足压一体机', '🟢正常', '张工')")
        cursor.execute("INSERT INTO products (name, code, category, lifecycle_status, pm_name) VALUES ('F20', 'F20-3D', '全足三维扫描仪', '🟡维护', '李工')")

        # 1. 基础信息预置维度
        base_dims = ["硬件控制板", "核心软件/UI", "通信协议/蓝牙", "数据传输格式"]
        for dim in base_dims:
            cursor.execute("INSERT INTO product_base_info (product_id, module_type, spec_name, version_code, description, maintainer) VALUES (1, ?, '', '', '', '')", (dim,))

        # 2. 参数知识库预置维度
        cursor.execute("INSERT INTO product_knowledge (product_id, collect_item, algorithm, report_metric, unit, clinical_meaning, maintainer) VALUES (1, '足底压力阵列', '', '', '', '', '')")
        cursor.execute("INSERT INTO product_knowledge (product_id, collect_item, algorithm, report_metric, unit, clinical_meaning, maintainer) VALUES (1, '三维足形扫描', '', '', '', '', '')")

        # 3. 改版测试预置维度
        cursor.execute("INSERT INTO product_tests (product_id, test_type, test_scope, result, metric_diff, tester, test_date) VALUES (1, '硬件适配测试', '', 'PASS', '', '', '')")

        # 4. 反馈与 Issues 预置模板行 (留空待填写)
        cursor.execute("INSERT INTO product_issues (product_id, feedback_date, customer_name, fault_module, issue_description, root_cause, status, owner) VALUES (1, '2026-08-24', '北京某康复医院', '硬件/传感器', '采样偶发断开', '', '处理中', '王工')")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("数据库架构更新完成！已包含完整的 Issues 维度表。")