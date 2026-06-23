"""
蓝绿部署系统
实现零停机部署和快速回滚
"""

import json
import time
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
from enum import Enum


class DeploymentStatus(Enum):
    """部署状态"""
    IDLE = "idle"
    DEPLOYING = "deploying"
    VERIFYING = "verifying"
    ACTIVE = "active"
    FAILED = "failed"
    ROLLING_BACK = "rolling_back"


@dataclass
class DeploymentRecord:
    """部署记录"""
    deployment_id: str
    version: str
    environment: str
    status: str
    start_time: float
    end_time: Optional[float] = None
    error_message: Optional[str] = None
    health_check_passed: bool = False


class BlueGreenDeployer:
    """
    蓝绿部署器
    
    维护两套环境，通过切换流量实现零停机部署
    """
    
    def __init__(self, environment: str = "production"):
        self.environment = environment
        self.blue_version: Optional[str] = None
        self.green_version: Optional[str] = None
        self.active_slot: str = "blue"  # 当前生效的环境
        self.deployment_history: list[DeploymentRecord] = []
        
        # 加载当前版本信息
        self._load_current_state()
    
    def _load_current_state(self):
        """从配置文件加载当前状态"""
        state_file = Path(f".deploy/{self.environment}/state.json")
        if state_file.exists():
            with open(state_file, "r") as f:
                state = json.load(f)
                self.blue_version = state.get("blue_version")
                self.green_version = state.get("green_version")
                self.active_slot = state.get("active_slot", "blue")
    
    def _save_state(self):
        """保存当前状态到配置文件"""
        state_file = Path(f".deploy/{self.environment}/state.json")
        state_file.parent.mkdir(exist_ok=True)
        
        with open(state_file, "w") as f:
            json.dump({
                "blue_version": self.blue_version,
                "green_version": self.green_version,
                "active_slot": self.active_slot,
                "updated_at": time.time()
            }, f, indent=2)
    
    def _get_inactive_slot(self) -> str:
        """获取当前未激活的环境槽位"""
        return "green" if self.active_slot == "blue" else "blue"
    
    def _get_inactive_version(self) -> Optional[str]:
        """获取未激活环境的版本"""
        if self.active_slot == "blue":
            return self.green_version
        return self.blue_version
    
    def deploy(self, new_version: str, health_check_url: str) -> DeploymentRecord:
        """
        执行蓝绿部署
        
        Args:
            new_version: 新版本号
            health_check_url: 健康检查URL
            
        Returns:
            部署记录
        """
        inactive_slot = self._get_inactive_slot()
        deployment_id = f"deploy_{int(time.time())}_{inactive_slot}"
        
        record = DeploymentRecord(
            deployment_id=deployment_id,
            version=new_version,
            environment=self.environment,
            status=DeploymentStatus.DEPLOYING.value,
            start_time=time.time()
        )
        
        print(f"[蓝绿部署] 开始部署 {new_version} 到 {inactive_slot} 环境")
        
        try:
            # 步骤1：部署到非活跃环境
            print(f"[蓝绿部署] 步骤1: 部署到 {inactive_slot}...")
            self._deploy_to_slot(inactive_slot, new_version)
            
            # 步骤2：健康检查
            print(f"[蓝绿部署] 步骤2: 健康检查...")
            record.status = DeploymentStatus.VERIFYING.value
            health_ok = self._health_check(health_check_url)
            
            if not health_ok:
                raise Exception("健康检查失败")
            
            record.health_check_passed = True
            print(f"[蓝绿部署] 健康检查通过")
            
            # 步骤3：切换流量
            print(f"[蓝绿部署] 步骤3: 切换流量到 {inactive_slot}...")
            self._switch_traffic(inactive_slot)
            
            # 更新状态
            if inactive_slot == "blue":
                self.blue_version = new_version
            else:
                self.green_version = new_version
            self.active_slot = inactive_slot
            self._save_state()
            
            record.status = DeploymentStatus.ACTIVE.value
            record.end_time = time.time()
            print(f"[蓝绿部署] 部署完成，{inactive_slot} 环境激活")
            
        except Exception as e:
            record.status = DeploymentStatus.FAILED.value
            record.error_message = str(e)
            record.end_time = time.time()
            print(f"[蓝绿部署] 部署失败: {e}")
        
        self.deployment_history.append(record)
        return record
    
    def rollback(self, health_check_url: str) -> DeploymentRecord:
        """
        回滚到上一个稳定版本
        
        Args:
            health_check_url: 健康检查URL
            
        Returns:
            部署记录
        """
        active_version = self._get_inactive_version()
        
        if not active_version:
            raise Exception("没有可回滚的版本")
        
        print(f"[蓝绿部署] 开始回滚到 {active_version}")
        
        inactive_slot = self._get_inactive_slot()
        deployment_id = f"rollback_{int(time.time())}_{inactive_slot}"
        
        record = DeploymentRecord(
            deployment_id=deployment_id,
            version=active_version,
            environment=self.environment,
            status=DeploymentStatus.ROLLING_BACK.value,
            start_time=time.time()
        )
        
        try:
            # 切换流量回旧环境
            self._switch_traffic(inactive_slot)
            self.active_slot = inactive_slot
            self._save_state()
            
            record.status = DeploymentStatus.ACTIVE.value
            record.end_time = time.time()
            print(f"[蓝绿部署] 回滚完成，现在激活 {inactive_slot}，版本 {active_version}")
            
        except Exception as e:
            record.status = DeploymentStatus.FAILED.value
            record.error_message = str(e)
            record.end_time = time.time()
            print(f"[蓝绿部署] 回滚失败: {e}")
        
        self.deployment_history.append(record)
        return record
    
    def _deploy_to_slot(self, slot: str, version: str):
        """部署到指定环境槽位"""
        # 模拟部署过程（实际环境应该是SSH或Docker部署）
        print(f"  -> 下载版本 {version} 到 {slot} 环境")
        time.sleep(0.5)
        print(f"  -> 配置 {slot} 环境")
        time.sleep(0.5)
        print(f"  -> 启动 {slot} 环境服务")
        time.sleep(0.5)
        print(f"  -> {slot} 环境部署完成")
    
    def _health_check(self, url: str, retries: int = 3) -> bool:
        """健康检查"""
        import urllib.request
        
        for i in range(retries):
            try:
                response = urllib.request.urlopen(url, timeout=5)
                if response.status == 200:
                    return True
            except Exception as e:
                print(f"  -> 健康检查尝试 {i+1}/{retries} 失败: {e}")
                time.sleep(2)
        
        return False
    
    def _switch_traffic(self, target_slot: str):
        """切换流量到目标环境"""
        # 模拟负载均衡器配置变更
        print(f"  -> 更新负载均衡器，将流量切换到 {target_slot}")
        time.sleep(0.5)
        print(f"  -> 流量切换完成")


# 使用示例：蓝绿部署演示
def demo_blue_green_deployment():
    """演示蓝绿部署流程"""
    
    print("=" * 60)
    print("蓝绿部署演示")
    print("=" * 60)
    
    deployer = BlueGreenDeployer("production")
    
    # 初始化：blue环境部署v1.0.0
    print("\n=== 初始化：部署v1.0.0到blue环境 ===")
    deployer.blue_version = "v1.0.0"
    deployer.active_slot = "blue"
    deployer._save_state()
    print("当前状态: blue=v1.0.0 (激活), green=None")
    
    # 部署v1.1.0
    print("\n=== 部署v1.1.0 ===")
    record = deployer.deploy(
        new_version="v1.1.0",
        health_check_url="http://localhost:8080/health"
    )
    print(f"部署状态: {record.status}")
    print(f"健康检查: {'通过' if record.health_check_passed else '失败'}")
    
    # 检查状态
    print("\n=== 部署后状态 ===")
    print(f"blue={deployer.blue_version}, green={deployer.green_version}")
    print(f"激活环境: {deployer.active_slot}")
    
    # 模拟部署失败并回滚
    print("\n=== 模拟：v1.2.0部署失败，回滚 ===")
    deployer.green_version = "v1.2.0"  # 模拟部署到green
    
    # 回滚
    rollback_record = deployer.rollback(
        health_check_url="http://localhost:8080/health"
    )
    print(f"回滚状态: {rollback_record.status}")
    print(f"回滚版本: {rollback_record.version}")
    
    print("\n=== 回滚后状态 ===")
    print(f"blue={deployer.blue_version}, green={deployer.green_version}")
    print(f"激活环境: {deployer.active_slot}")


if __name__ == "__main__":
    demo_blue_green_deployment()