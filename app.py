from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import sqlite3
import os
import random
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'supersecretkey'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///jobs.db'

# 创建数据库和表
def init_db():
    conn = sqlite3.connect('jobs.db')
    cursor = conn.cursor()
    # 删除旧表以重新创建（解决列缺失问题）
    cursor.execute('DROP TABLE IF EXISTS jobs')
    # 岗位表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS jobs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company_name TEXT NOT NULL,
        job_title TEXT NOT NULL,
        salary TEXT NOT NULL,
        requirements TEXT,
        location TEXT,
        post_date TEXT,
        job_type TEXT,
        experience_required TEXT,
        education_required TEXT,
        skills TEXT,
        benefits TEXT
    )
    ''')
    
    # 工作经历表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS work_experiences (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        job_id INTEGER,
        start_date TEXT NOT NULL,
        end_date TEXT,
        current_job BOOLEAN DEFAULT 0,
        satisfaction_rating INTEGER,
        performance_rating INTEGER,
        skills_used TEXT,
        challenges_faced TEXT,
        achievements TEXT,
        FOREIGN KEY (job_id) REFERENCES jobs (id)
    )
    ''')
    
    # 创建用户申请记录表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS job_applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_name TEXT DEFAULT '刘晋宇',
        job_id INTEGER,
        apply_date TEXT,
        FOREIGN KEY (job_id) REFERENCES jobs (id)
    )
    ''')
    
    # 插入更多的岗位数据，类似58同城的招聘信息
    cursor.execute('SELECT COUNT(*) FROM jobs')
    if cursor.fetchone()[0] == 0:
        sample_jobs = [
            # 互联网大厂岗位
            ('腾讯科技', '高级后端开发工程师', '30-50K·14薪', 
             '负责公司核心业务系统的设计和开发，优化系统性能和稳定性，参与技术架构设计和演进。', 
             '深圳', '2024-01-15', '全职', '3-5年', '本科及以上', 
             'Python, Java, 分布式系统, 微服务, MySQL, Redis', '五险一金, 年终奖, 股票期权, 免费三餐'),
            
            ('阿里巴巴', '前端开发工程师', '25-45K·15薪', 
             '负责电商平台的前端开发，优化用户体验和页面性能，使用现代前端框架构建响应式界面。', 
             '杭州', '2024-01-20', '全职', '2-4年', '本科及以上', 
             'React, Vue, TypeScript, Webpack, Node.js', '五险一金, 年终奖, 带薪年假, 健身房'),
            
            ('字节跳动', '数据分析师', '20-40K·15薪', 
             '负责用户行为数据分析，提供业务决策支持，构建数据可视化报表和分析模型。', 
             '北京', '2024-01-18', '全职', '1-3年', '本科及以上', 
             'Python, SQL, 数据分析, 可视化, Excel, PPT', '五险一金, 绩效奖金, 免费三餐, 弹性工作'),
            
            ('百度', 'AI算法工程师', '35-60K·14薪', 
             '负责机器学习模型的研发和优化，应用于搜索推荐系统，参与前沿AI技术的研究和应用。', 
             '北京', '2024-01-10', '全职', '3-5年', '硕士及以上', 
             'Python, TensorFlow, 深度学习, NLP, 机器学习', '五险一金, 项目奖金, 技术培训, 人才补贴'),
            
            # 更多互联网公司岗位
            ('美团', '产品经理', '20-40K·15薪', 
             '负责外卖平台的产品规划和迭代，协调研发团队，进行用户研究和需求分析。', 
             '北京', '2024-01-22', '全职', '2-4年', '本科及以上', 
             '产品设计, 用户研究, 数据分析, 项目管理', '五险一金, 年终奖, 晋升机会, 餐补'),
            
            ('华为', '测试工程师', '18-35K·14薪', 
             '负责软件产品的测试工作，编写测试用例和自动化脚本，保障产品质量。', 
             '深圳', '2024-01-16', '全职', '1-3年', '本科及以上', 
             'Python, 自动化测试, 性能测试, Selenium, Jmeter', '五险一金, 年终分红, 福利房, 班车'),
            
            ('网易', '游戏开发工程师', '25-50K·14薪', 
             '负责游戏客户端或服务端的开发，优化游戏性能，参与游戏核心玩法设计。', 
             '杭州', '2024-01-12', '全职', '2-5年', '本科及以上', 
             'C++, Unity, 游戏引擎, 网络编程, 3D数学', '五险一金, 游戏福利, 弹性工作, 下午茶'),
            
            ('京东', '运维工程师', '18-35K·14薪', 
             '负责服务器集群的运维和管理，保障系统稳定运行，参与自动化运维平台建设。', 
             '北京', '2024-01-14', '全职', '2-4年', '本科及以上', 
             'Linux, Docker, Kubernetes, 监控系统, 网络安全', '五险一金, 年终奖, 节假日福利, 年终奖'),
            
            # 金融科技公司岗位
            ('蚂蚁金服', '区块链工程师', '30-60K·15薪', 
             '负责区块链技术研发，参与金融级区块链平台构建，推动区块链应用落地。', 
             '杭州', '2024-01-17', '全职', '3-5年', '本科及以上', 
             'Go, Rust, 区块链, 密码学, 分布式系统', '五险一金, 股票期权, 年终奖金, 体检'),
            
            ('招商银行', '金融科技开发工程师', '20-40K·14薪', 
             '负责银行核心系统开发，参与数字化转型项目，保障系统安全稳定运行。', 
             '深圳', '2024-01-19', '全职', '2-4年', '本科及以上', 
             'Java, Spring, 金融知识, 安全开发, 高并发', '五险一金, 公积金高, 年终奖, 带薪年假'),
            
            # 创业公司岗位
            ('小红书', '全栈开发工程师', '25-45K·14薪', 
             '负责公司核心产品开发，同时承担前后端开发工作，参与技术架构设计。', 
             '上海', '2024-01-21', '全职', '2-4年', '本科及以上', 
             'React, Node.js, MongoDB, AWS, 微服务', '五险一金, 期权, 扁平管理, 弹性工作'),
            
            ('拼多多', '算法工程师', '30-50K·16薪', 
             '负责推荐系统算法优化，提升用户体验和商业价值，参与算法模型设计。', 
             '上海', '2024-01-13', '全职', '2-4年', '本科及以上', 
             'Python, 机器学习, 推荐系统, 数据挖掘', '五险一金, 高年终奖, 绩效奖金, 房补'),
            
            # 中小企业岗位
            ('北京科技有限公司', 'Java开发工程师', '15-25K·13薪', 
             '负责企业级应用开发，参与项目需求分析和设计，完成功能模块开发。', 
             '北京', '2024-01-11', '全职', '1-3年', '本科及以上', 
             'Java, Spring Boot, MySQL, Git, Linux', '五险一金, 周末双休, 年终奖, 节日福利'),
            
            ('上海网络科技公司', '前端开发实习生', '300-400元/天', 
             '协助前端开发工作，参与项目迭代，学习现代前端技术栈。', 
             '上海', '2024-01-23', '实习', '应届', '本科及以上', 
             'HTML, CSS, JavaScript, Vue, React', '实习补贴, 转正机会, 导师指导, 弹性工作'),
            
            ('广州软件技术公司', '测试工程师', '12-20K·13薪', 
             '负责软件产品测试，编写测试用例，执行测试并提交缺陷报告。', 
             '广州', '2024-01-24', '全职', '1-3年', '大专及以上', 
             '功能测试, 自动化测试, Jira, Bugzilla, SQL', '五险一金, 周末双休, 带薪年假, 培训机会'),
            
            ('深圳数据科技公司', '数据分析师', '15-25K·14薪', 
             '负责业务数据分析，制作报表，提供数据支持和决策建议。', 
             '深圳', '2024-01-25', '全职', '1-3年', '本科及以上', 
             'Excel, SQL, Python, 数据可视化, 统计学', '五险一金, 年终奖, 体检, 团建活动'),
            
            # 远程工作岗位
            ('远程工作', '全栈开发工程师', '20-35K', 
             '负责产品开发和维护，远程协作，灵活工作时间。', 
             '远程', '2024-01-26', '全职', '3-5年', '本科及以上', 
             'React, Node.js, MongoDB, Git, Docker', '五险一金, 远程工作, 弹性时间, 年终奖'),
            
            ('远程工作', 'Python开发工程师', '15-30K', 
             '负责Python后端开发，参与API设计和开发，优化性能。', 
             '远程', '2024-01-27', '全职', '2-4年', '本科及以上', 
             'Python, Django, Flask, MySQL, Redis', '五险一金, 远程工作, 弹性时间, 技术培训'),
            
            # 其他热门岗位
            ('字节跳动', 'iOS开发工程师', '25-45K·15薪', 
             '负责iOS应用开发，优化用户体验，解决性能问题。', 
             '北京', '2024-01-28', '全职', '2-4年', '本科及以上', 
             'Swift, Objective-C, iOS SDK, Git, 性能优化', '五险一金, 年终奖, 免费三餐, 健身房'),
            
            ('腾讯科技', 'Android开发工程师', '25-45K·14薪', 
             '负责Android应用开发，优化性能和用户体验，参与技术方案设计。', 
             '深圳', '2024-01-29', '全职', '2-4年', '本科及以上', 
             'Kotlin, Java, Android SDK, Git, 性能优化', '五险一金, 年终奖, 股票期权, 班车')
        ]
        
        cursor.executemany('''
        INSERT INTO jobs (company_name, job_title, salary, requirements, location, post_date, 
                         job_type, experience_required, education_required, skills, benefits)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', sample_jobs)
    
    conn.commit()
    conn.close()

@app.route('/')
def index():
    conn = sqlite3.connect('jobs.db')
    cursor = conn.cursor()
    
    # 获取筛选参数
    company = request.args.get('company')
    job_title = request.args.get('job_title')
    location = request.args.get('location')
    job_type = request.args.get('job_type')
    experience = request.args.get('experience')
    education = request.args.get('education')
    salary = request.args.get('salary')
    industry = request.args.get('industry')
    sort_by = request.args.get('sort_by', 'default')
    
    # 构建查询
    query = 'SELECT * FROM jobs WHERE 1=1'
    params = []
    
    if company:
        query += ' AND company_name LIKE ?'
        params.append(f'%{company}%')
    if job_title:
        query += ' AND job_title LIKE ?'
        params.append(f'%{job_title}%')
    if location:
        query += ' AND location LIKE ?'
        params.append(f'%{location}%')
    if job_type:
        query += ' AND job_type = ?'
        params.append(job_type)
    if experience and experience != '不限':
        query += ' AND experience_required LIKE ?'
        params.append(f'%{experience}%')
    if education and education != '不限':
        query += ' AND education_required LIKE ?'
        params.append(f'%{education}%')
    if salary == '高薪':
        # 高薪：25K以上
        query += " AND (salary LIKE '%25K%' OR salary LIKE '%26K%' OR salary LIKE '%27K%' OR salary LIKE '%28K%' OR salary LIKE '%29K%' OR salary LIKE '%30K%' OR salary LIKE '%35K%' OR salary LIKE '%40K%' OR salary LIKE '%45K%' OR salary LIKE '%50K%' OR salary LIKE '%60K%')"
    if industry:
        # 行业筛选（通过公司名称模糊匹配）
        query += ' AND company_name LIKE ?'
        params.append(f'%{industry}%')
    
    # 排序
    if sort_by == 'salary-desc':
        # 按照薪资降序排序
        query += ''' ORDER BY CASE 
            WHEN salary LIKE '%60K%' THEN 10
            WHEN salary LIKE '%50K%' THEN 9
            WHEN salary LIKE '%45K%' THEN 8
            WHEN salary LIKE '%40K%' THEN 7
            WHEN salary LIKE '%35K%' THEN 6
            WHEN salary LIKE '%30K%' THEN 5
            WHEN salary LIKE '%25K%' THEN 4
            WHEN salary LIKE '%20K%' THEN 3
            WHEN salary LIKE '%15K%' THEN 2
            ELSE 1
        END DESC, id DESC'''
    elif sort_by == 'salary-asc':
        # 按照薪资升序排序
        query += ''' ORDER BY CASE 
            WHEN salary LIKE '%60K%' THEN 10
            WHEN salary LIKE '%50K%' THEN 9
            WHEN salary LIKE '%45K%' THEN 8
            WHEN salary LIKE '%40K%' THEN 7
            WHEN salary LIKE '%35K%' THEN 6
            WHEN salary LIKE '%30K%' THEN 5
            WHEN salary LIKE '%25K%' THEN 4
            WHEN salary LIKE '%20K%' THEN 3
            WHEN salary LIKE '%15K%' THEN 2
            ELSE 1
        END ASC, id DESC'''
    elif sort_by == 'date':
        # 按照发布日期排序
        query += ' ORDER BY post_date DESC, id DESC'
    else:
        # 默认排序
        query += ' ORDER BY id DESC'
    
    cursor.execute(query, params)
    jobs = cursor.fetchall()
    
    # 获取所有工作经历
    cursor.execute('''
    SELECT we.*, j.company_name, j.job_title 
    FROM work_experiences we
    JOIN jobs j ON we.job_id = j.id
    ORDER BY we.start_date DESC
    ''')
    experiences = cursor.fetchall()
    
    # 获取推荐岗位
    recommended_jobs = get_recommended_jobs(cursor)
    
    conn.close()
    
    return render_template('index.html', jobs=jobs, experiences=experiences, 
                         recommended_jobs=recommended_jobs, user_name='刘晋宇')

def get_recommended_jobs(cursor):
    """根据用户工作经历推荐岗位"""
    # 获取用户最近的工作经历和技能
    cursor.execute('''
    SELECT we.skills_used, we.satisfaction_rating
    FROM work_experiences we
    JOIN jobs j ON we.job_id = j.id
    WHERE we.satisfaction_rating >= 4
    ORDER BY we.start_date DESC
    LIMIT 3
    ''')
    recent_experiences = cursor.fetchall()
    
    if not recent_experiences:
        # 如果没有工作经历，返回随机岗位
        cursor.execute('SELECT * FROM jobs ORDER BY RANDOM() LIMIT 3')
        return cursor.fetchall()
    
    # 提取用户擅长的技能
    user_skills = set()
    for exp in recent_experiences:
        if exp[0]:  # skills_used
            skills = [s.strip().lower() for s in exp[0].split(',')]
            user_skills.update(skills)
    
    # 获取所有岗位并计算匹配度
    cursor.execute('SELECT * FROM jobs')
    all_jobs = cursor.fetchall()
    
    job_scores = []
    for job in all_jobs:
        score = 0
        job_skills = job[10].split(',') if job[10] else []
        job_skills = [s.strip().lower() for s in job_skills]
        
        # 技能匹配度
        for skill in job_skills:
            if skill.lower() in user_skills:
                score += 2
        
        # 检查该岗位是否已经工作过
        cursor.execute('SELECT COUNT(*) FROM work_experiences WHERE job_id = ?', (job[0],))
        if cursor.fetchone()[0] > 0:
            score -= 5  # 降低已工作过岗位的推荐度
        
        job_scores.append((job, score))
    
    # 按分数排序并返回前3个
    job_scores.sort(key=lambda x: x[1], reverse=True)
    return [job for job, score in job_scores[:3]]

# 第一个add_job函数定义已注释，因为系统预设岗位不允许添加
# @app.route('/add', methods=['GET', 'POST'])
# def add_job():
#     if request.method == 'POST':
#         company_name = request.form['company_name']
#         job_title = request.form['job_title']
#         salary = request.form['salary']
#         requirements = request.form['requirements']
#         location = request.form['location']
#         post_date = request.form['post_date']
#         notes = request.form['notes']
#         
#         conn = sqlite3.connect('jobs.db')
#         cursor = conn.cursor()
#         cursor.execute(
#             'INSERT INTO jobs (company_name, job_title, salary, requirements, location, post_date, notes) VALUES (?, ?, ?, ?, ?, ?, ?)',
#             (company_name, job_title, salary, requirements, location, post_date, notes)
#         )
#         conn.commit()
#         conn.close()
#         
#         flash('岗位添加成功！')
#         return redirect(url_for('index'))
#     
#     return render_template('add_job.html', user_name='刘晋宇')

# 岗位编辑功能已禁用，因为系统预设岗位不允许修改
# 重复的路由定义已移除

@app.route('/apply/<int:job_id>')
def apply_job(job_id):
    conn = sqlite3.connect('jobs.db')
    cursor = conn.cursor()
    
    # 检查该岗位是否已经在申请中或工作中
    cursor.execute('SELECT * FROM work_experiences WHERE job_id = ? AND end_date IS NULL', (job_id,))
    if cursor.fetchone():
        flash('您已经在申请或从事这个岗位了！')
        conn.close()
        return redirect(url_for('index'))
    
    # 获取岗位信息
    cursor.execute('SELECT * FROM jobs WHERE id=?', (job_id,))
    job = cursor.fetchone()
    
    # 开始新的工作经历
    start_date = datetime.now().strftime('%Y-%m-%d')
    cursor.execute(
        'INSERT INTO work_experiences (job_id, start_date, current_job) VALUES (?, ?, ?)',
        (job_id, start_date, True)
    )
    
    # 将其他当前工作标记为非当前
    cursor.execute('UPDATE work_experiences SET current_job = 0 WHERE id != last_insert_rowid() AND current_job = 1')
    
    # 记录申请历史
    apply_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    cursor.execute(
        'INSERT INTO job_applications (user_name, job_id, apply_date) VALUES (?, ?, ?)',
        ('刘晋宇', job_id, apply_date)
    )
    
    conn.commit()
    conn.close()
    
    flash(f'成功申请岗位：{job[2]} - {job[1]}！请记录您的工作进展。')
    return redirect(url_for('index'))

@app.route('/complete_experience/<int:exp_id>', methods=['GET', 'POST'])
def complete_experience(exp_id):
    conn = sqlite3.connect('jobs.db')
    cursor = conn.cursor()
    
    if request.method == 'POST':
        end_date = request.form['end_date']
        satisfaction = request.form['satisfaction']
        performance = request.form['performance']
        skills_used = request.form['skills_used']
        challenges = request.form['challenges']
        achievements = request.form['achievements']
        
        cursor.execute('''
        UPDATE work_experiences 
        SET end_date = ?, satisfaction_rating = ?, performance_rating = ?, 
            skills_used = ?, challenges_faced = ?, achievements = ?, current_job = 0
        WHERE id = ?
        ''', (end_date, satisfaction, performance, skills_used, challenges, achievements, exp_id))
        
        conn.commit()
        conn.close()
        
        flash('工作经历记录已完成！')
        return redirect(url_for('index'))
    
    # 获取工作经历信息
    cursor.execute('''
    SELECT we.*, j.company_name, j.job_title, j.skills 
    FROM work_experiences we
    JOIN jobs j ON we.job_id = j.id
    WHERE we.id = ?
    ''', (exp_id,))
    experience = cursor.fetchone()
    conn.close()
    
    return render_template('complete_experience.html', experience=experience, user_name='刘晋宇')

@app.route('/job_analysis')
def job_analysis():
    """岗位统计分析和职业建议"""
    # 使用模拟数据，假装用户已经换了好几个岗位
    job_stats = [
        ('高级Python工程师', '字节跳动', 4.8, 4.7, 'Python, Django, Flask, Redis, Docker'),
        ('全栈开发工程师', '腾讯', 4.5, 4.6, 'JavaScript, React, Node.js, MySQL, AWS'),
        ('前端开发工程师', '阿里巴巴', 4.3, 4.4, 'Vue.js, HTML5, CSS3, Webpack, TypeScript'),
        ('数据分析师', '百度', 4.0, 4.2, 'Python, Pandas, NumPy, Matplotlib, SQL')
    ]
    
    top_skills = [
        ('Python, Django, Flask', 3),
        ('JavaScript, React', 2),
        ('MySQL, Redis', 2),
        ('Docker, AWS', 1),
        ('Vue.js, TypeScript', 1)
    ]
    
    preferred_job_types = [
        ('全职', 4.5),
        ('实习', 4.0),
        ('兼职', 3.8)
    ]
    
    # 生成分析建议
    suggestions = generate_career_suggestions(job_stats, top_skills, preferred_job_types)
    
    return render_template('job_analysis.html', job_stats=job_stats, top_skills=top_skills,
                          preferred_job_types=preferred_job_types, suggestions=suggestions, user_name='刘晋宇')

def generate_career_suggestions(job_stats, top_skills, preferred_job_types):
    """生成职业发展建议"""
    suggestions = []
    
    if job_stats:
        best_job = job_stats[0]
        suggestions.append(f"根据您的工作记录，您在{best_job[1]}担任{best_job[0]}时满意度最高，建议您重点关注类似岗位。")
    
    if top_skills:
        skills = []
        for skill_data in top_skills[:3]:
            if skill_data[0]:
                skills.extend([s.strip() for s in skill_data[0].split(',')])
        if skills:
            suggestions.append(f"您在{', '.join(skills[:5])}等技能方面表现出色，这些是您的核心竞争力。")
    
    if preferred_job_types:
        best_type = preferred_job_types[0]
        suggestions.append(f"您对{best_type[0]}类型的工作满意度较高，建议优先考虑此类岗位。")
    
    if not suggestions:
        suggestions.append("建议您尝试不同类型的岗位，积累更多工作经验，以便系统为您提供更准确的职业建议。")
    
    return suggestions

# 删除原有的编辑和添加岗位功能，因为现在是系统预设岗位
@app.route('/delete/<int:job_id>')
def delete_job(job_id):
    flash('系统预设岗位不可删除！')
    return redirect(url_for('index'))

# @app.route('/edit/<int:job_id>', methods=['GET', 'POST'])
# def edit_job(job_id):
#     flash('系统预设岗位不可编辑！')
#     return redirect(url_for('index'))

@app.route('/add', methods=['GET', 'POST'])
def add_job():
    flash('系统预设岗位不可添加！请从现有岗位中选择。')
    return redirect(url_for('index'))

@app.route('/my_applications')
def my_applications():
    """查看用户的申请记录"""
    # 使用模拟数据显示申请记录
    applications = [
        (1, '字节跳动', '高级Python工程师', '35k-50k', '北京', '2025-10-01', True, None),  # 进行中
        (2, '腾讯', '全栈开发工程师', '30k-45k', '深圳', '2025-09-15', False, '2025-10-20'),  # 已结束
        (3, '阿里巴巴', '前端开发工程师', '25k-40k', '杭州', '2025-09-01', False, None),  # 申请中
        (4, '百度', '数据分析师', '20k-35k', '北京', '2025-08-20', False, '2025-09-20'),  # 已结束
        (5, '美团', '后端开发工程师', '28k-42k', '北京', '2025-08-10', False, None)  # 申请中
    ]
    
    # 获取当前日期
    current_date = datetime.now().strftime('%Y-%m-%d')
    return render_template('my_applications.html', applications=applications, user_name='刘晋宇', current_date=current_date)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)