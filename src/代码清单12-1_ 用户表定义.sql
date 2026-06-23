CREATE TABLE users (
    id VARCHAR(36) PRIMARY KEY,           -- UUID主键
    username VARCHAR(50) NOT NULL UNIQUE,  -- 用户名
    email VARCHAR(100) NOT NULL UNIQUE,   -- 邮箱
    department VARCHAR(100),               -- 部门
    role VARCHAR(20) NOT NULL DEFAULT 'employee',  -- 角色：employee/manager/admin
    manager_id VARCHAR(36),                -- 主管ID（外键指向users.id）
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (manager_id) REFERENCES users(id)
);