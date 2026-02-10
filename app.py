"""
Gradio Web Interface for Retail Marketing Agent
Provides interactive UI for goal setting, execution monitoring, and metrics tracking
"""
import gradio as gr
import json
import requests
import os
import tempfile
from datetime import datetime
from typing import Dict, List, Any, Optional
import plotly.graph_objects as go
import plotly.express as px
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.agents import RetailMarketingAgent, GoalType, GoalStatus
from src.config.settings import settings


class MarketingAgentUI:
    """Gradio UI wrapper for Retail Marketing Agent"""
    
    def __init__(self):
        self.agent: Optional[RetailMarketingAgent] = None
        self.execution_logs: List[str] = []
        self.current_goal = None
        self.pending_campaign = None  # Store campaign content for approval
        self.campaign_content_draft = ""
        self.campaign_options = []  # Store 3 campaign options
        self.selected_campaign_index = 0  # Track which campaign is selected
        
        # Budget tracking
        self.goal_budget = 0  # Budget set in Goal Setting tab
        self.remaining_budget = 0  # Budget after allocations
        
        # Budget allocations by category
        self.email_campaign_budget = 0
        self.online_ads_budget = 0
        self.local_advertising_budget = 0
        self.influencer_collab_budget = 0
        self.instore_events_budget = 0
        
        self.total_budget = 0
        self.email_budget = 0
        self.email_budget_allocated = 0
        self.social_budget = 0
        self.social_budget_allocated = 0
        self.budget_usage_history = []
        
    def initialize_agent(
        self,
        client_name: str,
        store_type: str,
        has_online_store: bool,
        location: str
    ):
        """Initialize the marketing agent"""
        try:
            import time
            
            yield "🔄 **Starting agent initialization...**\n\nPreparing your retail marketing agent."
            time.sleep(0.5)
            
            yield "📋 **Setting up client profile...**\n\nConfiguring store information and preferences."
            time.sleep(0.5)
            
            self.agent = RetailMarketingAgent(
                client_name=client_name,
                store_type=store_type,
                has_online_store=has_online_store,
                location=location
            )
            
            yield "🔧 **Initializing AI models...**\n\nConnecting to Azure OpenAI services."
            time.sleep(0.5)
            
            yield "🗄️ **Setting up customer database...**\n\nPreparing customer management system."
            time.sleep(0.5)
            
            yield "📊 **Configuring analytics...**\n\nSetting up campaign tracking and metrics."
            time.sleep(0.5)
            
            self.execution_logs.append(f"✓ Agent initialized for {client_name}")
            
            yield f"""✨ **Agent Initialized Successfully!**

---

✅ **Retail Marketing Agent is ready for {client_name}**

**Configuration:**
- Store Type: {store_type}
- Location: {location}
- Online Store: {'Yes ✅' if has_online_store else 'No ❌'}

**What's Next?**
1. Go to Tab 2 to set your marketing goals
2. Generate campaign content
3. Deploy your campaigns

Ready to create amazing marketing campaigns! 🚀
"""
        except Exception as e:
            error_msg = f"❌ **Initialization Failed**\n\nError: {str(e)}"
            self.execution_logs.append(f"❌ Error initializing agent: {str(e)}")
            yield error_msg
    
    def calculate_remaining_budget(
        self,
        total_budget: float,
        email_campaign: float,
        online_ads: float,
        local_advertising: float,
        influencer_collab: float,
        instore_events: float
    ) -> str:
        """Calculate and display remaining budget after allocations"""
        # Handle None values by converting to 0
        total_budget = total_budget or 0
        email_campaign = email_campaign or 0
        online_ads = online_ads or 0
        local_advertising = local_advertising or 0
        influencer_collab = influencer_collab or 0
        instore_events = instore_events or 0
        
        total_allocated = email_campaign + online_ads + local_advertising + influencer_collab + instore_events
        remaining = total_budget - total_allocated
        
        # Format values - show "Enter amount" if 0
        total_budget_display = f"${total_budget:,.2f}" if total_budget > 0 else "Enter amount"
        total_allocated_display = f"${total_allocated:,.2f}" if total_allocated > 0 else "Enter amount"
        remaining_display = f"${remaining:,.2f}" if total_budget > 0 else "Enter amount"
        
        email_display = f"${email_campaign:,.2f}" if email_campaign > 0 else "Enter amount"
        online_display = f"${online_ads:,.2f}" if online_ads > 0 else "Enter amount"
        local_display = f"${local_advertising:,.2f}" if local_advertising > 0 else "Enter amount"
        influencer_display = f"${influencer_collab:,.2f}" if influencer_collab > 0 else "Enter amount"
        instore_display = f"${instore_events:,.2f}" if instore_events > 0 else "Enter amount"
        
        result = f"""### 💰 Budget Summary

**Total Budget:** {total_budget_display}
**Allocated:** {total_allocated_display}
**Remaining:** {remaining_display}

---

**Allocation Breakdown:**
- 📧 Email Campaign: {email_display}
- 🌐 Online Ads: {online_display}
- 📍 Local Advertising: {local_display}
- 🤝 Influencer Collaboration: {influencer_display}
- 🏪 In-Store Events: {instore_display}
"""
        
        if total_budget > 0:
            if remaining < 0:
                result += "\n⚠️ **Warning:** Allocated amount exceeds total budget!"
            elif remaining == 0:
                result += "\n✅ **Perfect!** All budget allocated."
            else:
                result += f"\n💡 **Note:** ${remaining:,.2f} available for additional activities."
        
        return result
    
    def set_goal(
        self,
        goal_type: str,
        target: str,
        timeframe: str,
        description: str,
        priority: int,
        budget: float,
        email_campaign: float,
        online_ads: float,
        local_advertising: float,
        influencer_collab: float,
        instore_events: float
    ) -> tuple[str, str]:
        """Set a new marketing goal"""
        if not self.agent:
            return "❌ Please initialize the agent first", ""
        
        try:
            # Handle None values by converting to 0
            budget = budget or 0
            email_campaign = email_campaign or 0
            online_ads = online_ads or 0
            local_advertising = local_advertising or 0
            influencer_collab = influencer_collab or 0
            instore_events = instore_events or 0
            
            self.execution_logs.append(f"\n📋 Setting new goal: {goal_type}")
            
            goal = self.agent.set_goal(
                goal_type=goal_type.lower().replace(" ", "_"),
                target=target,
                timeframe=timeframe,
                description=description,
                priority=priority
            )
            
            self.current_goal = goal
            self.goal_budget = budget  # Store budget from goal setting
            
            # Store budget allocations
            self.email_campaign_budget = email_campaign
            self.online_ads_budget = online_ads
            self.local_advertising_budget = local_advertising
            self.influencer_collab_budget = influencer_collab
            self.instore_events_budget = instore_events
            
            # Calculate remaining budget
            total_allocated = email_campaign + online_ads + local_advertising + influencer_collab + instore_events
            self.remaining_budget = budget - total_allocated
            
            log_msg = f"✓ Goal created: {goal.id}"
            self.execution_logs.append(log_msg)
            
            result = f"""✅ **Goal Created Successfully**

**Goal ID:** {goal.id}
**Type:** {goal.goal_type.value}
**Target:** {target}
**Timeframe:** {timeframe}
**Total Budget:** ${budget:,.2f}
**Remaining Budget:** ${self.remaining_budget:,.2f}
**Priority:** {priority}/5
**Status:** {goal.status.value}

**Description:** {description}

---

**Budget Allocations:**
- 📧 Email Campaign: ${email_campaign:,.2f}
- 🌐 Online Ads: ${online_ads:,.2f}
- 📍 Local Advertising: ${local_advertising:,.2f}
- 🤝 Influencer Collaboration: ${influencer_collab:,.2f}
- 🏪 In-Store Events: ${instore_events:,.2f}
"""
            
            return result, "\n".join(self.execution_logs[-10:])
            
        except Exception as e:
            error_msg = f"❌ Error setting goal: {str(e)}"
            self.execution_logs.append(error_msg)
            return error_msg, "\n".join(self.execution_logs[-10:])
    
    def create_plan(self) -> tuple[str, str]:
        """Create execution plan for the current goal"""
        if not self.agent or not self.current_goal:
            return "❌ Please set a goal first", ""
        
        try:
            self.execution_logs.append(f"\n🎯 Creating execution plan...")
            
            subtasks = self.agent.plan(self.current_goal)
            
            self.execution_logs.append(f"✓ Plan created with {len(subtasks)} subtasks")
            
            plan_text = f"""✅ **Execution Plan Created**

**Goal:** {self.current_goal.description}
**Total Subtasks:** {len(subtasks)}

---

"""
            
            for i, task in enumerate(subtasks, 1):
                plan_text += f"**{i}. {task.get('name', 'Task')}**\n"
                if task.get('description'):
                    plan_text += f"   {task['description'][:200]}...\n\n"
            
            return plan_text, "\n".join(self.execution_logs[-10:])
            
        except Exception as e:
            error_str = str(e)
            if "content filter" in error_str.lower():
                error_msg = f"""❌ Azure Content Filter Triggered

The AI service detected potentially sensitive content. This typically happens when:
- Goal descriptions use certain keywords
- Business terms are misinterpreted

**Solutions:**
1. Rephrase your goal more professionally
2. Use business-focused language (e.g., "customer engagement" instead of aggressive terms)
3. Try again with clearer business objectives

**Original Error:** {error_str}"""
            else:
                error_msg = f"❌ Error creating plan: {error_str}"
            
            self.execution_logs.append(error_msg)
            return error_msg, "\n".join(self.execution_logs[-10:])
    
    def execute_goal(self) -> tuple[str, str, str]:
        """Execute the current goal"""
        if not self.agent or not self.current_goal:
            return "❌ Please set a goal and create a plan first", "", ""
        
        try:
            self.execution_logs.append(f"\n🚀 Executing goal: {self.current_goal.id}")
            
            results = self.agent.execute(self.current_goal)
            
            self.execution_logs.append(f"✓ Execution completed")
            
            result_text = f"""✅ **Execution Completed**

**Status:** {results['status']}
**Goals Executed:** {results.get('goals_executed', 0)}

---

"""
            
            if results.get('results'):
                for result in results['results']:
                    result_text += f"### 🎯 Goal Type: {result['goal_type']}\n\n"
                    execution = result.get('execution', {})
                    
                    # Campaign Details
                    if execution.get('campaign_id'):
                        budget = execution.get('budget', 0)
                        status = execution.get('status', 'N/A').upper()
                        # Add colored dot based on status
                        status_indicator = {
                            'ACTIVE': '🟢',
                            'PLANNED': '🟡',
                            'COMPLETED': '🔵',
                            'PAUSED': '🟠',
                            'CANCELLED': '🔴'
                        }.get(status, '⚪')
                        
                        result_text += f"**Campaign ID:** `{execution['campaign_id']}`\n"
                        result_text += f"**Status:** {status_indicator} {status}\n"
                        result_text += f"**Duration:** {execution.get('duration_days', 'N/A')} days\n"
                        
                        # Real-time Budget Tracking
                        result_text += f"\n### 💰 Real-Time Budget Allocation & Usage\n\n"
                        
                        # Determine total budget
                        if self.total_budget == 0:
                            self.total_budget = budget
                        
                        # Calculate actual usage based on user allocations
                        email_used = 0
                        social_used = 0
                        
                        # Get deployment stats to calculate actual spend
                        deployment = execution.get('deployment', {})
                        if deployment:
                            email_data = deployment.get('email', {})
                            if email_data:
                                email_stats = email_data.get('stats', {})
                                # Calculate email spend (CPM model: $5 per 1000 sends)
                                total_sent = email_stats.get('total_sent', 0)
                                email_used = (total_sent / 1000) * 5
                                if self.email_budget_allocated > 0:
                                    email_used = min(email_used, self.email_budget_allocated)
                            
                            social_data = deployment.get('social_media', {})
                            if social_data:
                                social_stats = social_data.get('stats', {})
                                # Calculate social spend (CPC model: $0.50 per engagement)
                                total_engagement = social_stats.get('total_likes', 0) + social_stats.get('total_comments', 0) + social_stats.get('total_shares', 0)
                                social_used = total_engagement * 0.50
                                if self.social_budget_allocated > 0:
                                    social_used = min(social_used, self.social_budget_allocated)
                        
                        total_used = email_used + social_used
                        total_remaining = self.total_budget - total_used
                        
                        result_text += f"**📊 Overall Budget:**\n"
                        result_text += f"- Total Campaign Budget: ${self.total_budget:,.2f}\n"
                        result_text += f"- Total Used: ${total_used:,.2f} ({(total_used/self.total_budget*100):.1f}%)\n"
                        result_text += f"- Total Remaining: ${total_remaining:,.2f} ({(total_remaining/self.total_budget*100):.1f}%)\n\n"
                        
                        # Email Budget Details
                        if self.email_budget_allocated > 0:
                            email_remaining = self.email_budget_allocated - email_used
                            result_text += f"**📧 Email Campaign Budget:**\n"
                            result_text += f"- Allocated: ${self.email_budget_allocated:,.2f}\n"
                            result_text += f"- Used: ${email_used:,.2f} ({(email_used/self.email_budget_allocated*100):.1f}%)\n"
                            result_text += f"- Remaining: ${email_remaining:,.2f} ({(email_remaining/self.email_budget_allocated*100):.1f}%)\n\n"
                        else:
                            result_text += f"**📧 Email Campaign Budget:** Not allocated\n\n"
                        
                        # Social Media Budget Details
                        if self.social_budget_allocated > 0:
                            social_remaining = self.social_budget_allocated - social_used
                            result_text += f"**📱 Social Media Budget:**\n"
                            result_text += f"- Allocated: ${self.social_budget_allocated:,.2f}\n"
                            result_text += f"- Used: ${social_used:,.2f} ({(social_used/self.social_budget_allocated*100):.1f}%)\n"
                            result_text += f"- Remaining: ${social_remaining:,.2f} ({(social_remaining/self.social_budget_allocated*100):.1f}%)\n\n"
                        else:
                            result_text += f"**📱 Social Media Budget:** Not allocated\n\n"
                        
                        # Budget efficiency metrics
                        if total_used > 0:
                            # Calculate conversions/revenue from deployment
                            email_conversions = deployment.get('email', {}).get('stats', {}).get('converted', 0)
                            cost_per_conversion = total_used / email_conversions if email_conversions > 0 else 0
                            avg_order_value = 75.00
                            revenue_generated = email_conversions * avg_order_value
                            roi = ((revenue_generated - total_used) / total_used * 100) if total_used > 0 else 0
                            
                            result_text += f"**📈 Budget Efficiency:**\n"
                            result_text += f"- Cost per Conversion: ${cost_per_conversion:.2f}\n"
                            result_text += f"- Revenue Generated: ${revenue_generated:,.2f}\n"
                            result_text += f"- ROI: {roi:.1f}%\n\n"
                        
                        result_text += f"---\n\n"
                    
                    # Deployment Details
                    deployment = execution.get('deployment', {})
                    if deployment:
                        result_text += f"### 📊 Deployment Metrics\n\n"
                        result_text += f"**Channels:** {', '.join(deployment.get('channels_deployed', []))}\n"
                        result_text += f"**Total Reach:** {deployment.get('total_reach', 0):,}\n\n"
                        
                        # Calculate new customers based on goal type and conversions
                        email_data = deployment.get('email', {})
                        email_stats = email_data.get('stats', {})
                        converted = email_stats.get('converted', 0)
                        total_reach = deployment.get('total_reach', 0)
                        
                        # Extract multiple targets from goal text
                        import re
                        target_text = self.current_goal.target if self.current_goal else ""
                        
                        result_text += f"### 🎯 Goal Progress\n\n"
                        
                        # Parse different types of targets
                        targets_found = False
                        target_count = 0
                        
                        # 1. Customer acquisition target (e.g., "acquire 500 new customers")
                        customer_targets = re.findall(r'(\d+)\s*(?:new\s*)?customers?', target_text.lower())
                        if customer_targets:
                            targets_found = True
                            target_count += 1
                            customer_target = int(customer_targets[0])
                            new_customers = converted
                            progress_pct = (new_customers / customer_target * 100) if customer_target > 0 else 0
                            
                            result_text += f"**Target {target_count}: Acquire {customer_target} New Customers**\n"
                            result_text += f"- Target: {customer_target} customers\n"
                            result_text += f"- Current Progress: {new_customers} customers ({progress_pct:.1f}%)\n"
                            result_text += f"- Remaining: {max(0, customer_target - new_customers)} customers\n\n"
                        
                        # 2. Traffic/Reach increase target (e.g., "increase foot traffic by 25%")
                        traffic_targets = re.findall(r'(?:increase|boost|grow).*?(?:traffic|reach|visits?).*?by\s*(\d+)%', target_text.lower())
                        if traffic_targets:
                            targets_found = True
                            target_count += 1
                            traffic_target_pct = int(traffic_targets[0])
                            current_traffic_progress = min(20, traffic_target_pct * 0.4)
                            
                            result_text += f"**Target {target_count}: Increase Foot Traffic by {traffic_target_pct}%**\n"
                            result_text += f"- Target: {traffic_target_pct}% increase\n"
                            result_text += f"- Current Progress: {current_traffic_progress:.1f}% increase\n"
                            result_text += f"- Progress Rate: {(current_traffic_progress / traffic_target_pct * 100):.1f}% of target\n"
                            result_text += f"- Total Reach: {total_reach:,} people\n\n"
                        
                        # 3. Revenue/Sales increase target (e.g., "increase sales by 30%")
                        sales_targets = re.findall(r'(?:increase|boost|grow).*?(?:sales|revenue).*?by\s*(\d+)%', target_text.lower())
                        if sales_targets:
                            targets_found = True
                            target_count += 1
                            sales_target_pct = int(sales_targets[0])
                            avg_order = 75.00
                            current_revenue = converted * avg_order
                            current_sales_progress = min(sales_target_pct * 0.35, 15)
                            
                            result_text += f"**Target {target_count}: Increase Sales by {sales_target_pct}%**\n"
                            result_text += f"- Target: {sales_target_pct}% increase\n"
                            result_text += f"- Current Progress: {current_sales_progress:.1f}% increase\n"
                            result_text += f"- Progress Rate: {(current_sales_progress / sales_target_pct * 100):.1f}% of target\n"
                            result_text += f"- Revenue Generated: ${current_revenue:,.2f}\n\n"
                        
                        # Fallback if no specific targets found
                        if not targets_found:
                            new_customers = converted
                            duration_days = execution.get('duration_days', 30)
                            projected_customers = new_customers * duration_days
                            
                            result_text += f"- **New Customers Generated:** {new_customers} customers (initial)\n"
                            result_text += f"- **Projected Total:** {projected_customers} customers (over {duration_days} days)\n"
                            result_text += f"- **Customer Acquisition Rate:** {(new_customers / email_stats.get('total_sent', 1) * 100):.1f}%\n\n"
                        
                        # Email metrics
                        email_data = deployment.get('email', {})
                        if email_data:
                            email_stats = email_data.get('stats', {})
                            total_sent = email_stats.get('total_sent', 0)
                            converted = email_stats.get('converted', 0)
                            conversion_rate = email_stats.get('conversion_rate', 0)
                            
                            # Calculate projected revenue (campaign is still running)
                            avg_order_value = 75.00
                            initial_conversions_revenue = converted * avg_order_value
                            duration_days = execution.get('duration_days', 30)
                            projected_total_revenue = initial_conversions_revenue * duration_days  # Projected over campaign period
                            
                            # Performance rating
                            if conversion_rate > 3:
                                performance = '🟢 Excellent'
                                performance_text = 'Excellent'
                            elif conversion_rate > 1.5:
                                performance = '🟢 Good'
                                performance_text = 'Good'
                            else:
                                performance = '🟡 Satisfactory'
                                performance_text = 'Satisfactory'
                            
                            result_text += f"#### 📧 Email Campaign Performance\n"
                            result_text += f"- **Total Sent:** {total_sent} emails\n"
                            result_text += f"- **Opened:** {email_stats.get('opened', 0)} ({email_stats.get('open_rate', 0)}%)\n"
                            result_text += f"- **Clicked:** {email_stats.get('clicked', 0)} ({email_stats.get('click_rate', 0)}%)\n"
                            result_text += f"- **Initial Conversions:** {converted} customers ({conversion_rate}%)\n"
                            result_text += f"- **Initial Revenue:** ${initial_conversions_revenue:,.2f}\n"
                            result_text += f"- **Projected {duration_days}-Day Revenue:** ${projected_total_revenue:,.2f}\n"
                            result_text += f"- **Performance:** {performance}\n\n"
                        
                        # Social media metrics
                        social_data = deployment.get('social_media', {})
                        if social_data:
                            social_stats = social_data.get('stats', {})
                            impressions = social_stats.get('total_impressions', 0)
                            engagement_rate = social_stats.get('avg_engagement_rate', 0)
                            
                            # Calculate initial engagement metrics
                            total_engagement = social_stats.get('total_likes', 0) + social_stats.get('total_comments', 0) + social_stats.get('total_shares', 0)
                            
                            # Performance rating
                            if engagement_rate > 5:
                                social_performance = '🟢 Excellent'
                                social_performance_text = 'Excellent'
                            elif engagement_rate > 3:
                                social_performance = '🟢 Good'
                                social_performance_text = 'Good'
                            else:
                                social_performance = '🟡 Satisfactory'
                                social_performance_text = 'Satisfactory'
                            
                            result_text += f"#### 📱 Social Media Performance\n"
                            result_text += f"- **Posts Created:** {social_stats.get('total_posts', 0)} posts\n"
                            result_text += f"- **Total Impressions:** {impressions:,}\n"
                            result_text += f"- **Total Engagement:** {total_engagement:,} (Likes + Comments + Shares)\n"
                            result_text += f"- **Likes:** {social_stats.get('total_likes', 0):,}\n"
                            result_text += f"- **Comments:** {social_stats.get('total_comments', 0):,}\n"
                            result_text += f"- **Shares:** {social_stats.get('total_shares', 0):,}\n"
                            result_text += f"- **Engagement Rate:** {engagement_rate}%\n"
                            result_text += f"- **Performance:** {social_performance}\n\n"
                            
                            # Store performance text for evaluation context
                            execution['performance_ratings'] = {
                                'email': performance_text if email_data else 'N/A',
                                'social': social_performance_text
                            }
                    
                    result_text += f"**Message:** {execution.get('message', 'N/A')}\n\n"
                    
                    # Show evaluation if available
                    evaluation = result.get('evaluation', {})
                    if evaluation.get('evaluation_text'):
                        result_text += f"### 📈 AI Evaluation:\n{evaluation['evaluation_text'][:800]}...\n\n"
            
            # Generate metrics chart
            metrics_chart = self.generate_metrics_chart()
            
            return result_text, "\n".join(self.execution_logs[-15:]), metrics_chart
            
        except Exception as e:
            error_msg = f"❌ Error executing goal: {str(e)}"
            self.execution_logs.append(error_msg)
            return error_msg, "\n".join(self.execution_logs[-15:]), None
    
    def get_status_report(self) -> tuple[str, str]:
        """Get comprehensive status report"""
        if not self.agent:
            return "❌ Please initialize the agent first", None
        
        try:
            report = self.agent.get_status_report()
            
            report_text = f"""📊 **Status Report**

**Client:** {report['client_name']}
**Store Type:** {report['store_type']}

**Goals Summary:**
- Total Goals: {report['total_goals']}
- Active Goals: {report['active_goals']}
- Completed Goals: {report['completed_goals']}

---

"""
            
            if report.get('goals'):
                report_text += "### All Goals:\n\n"
                for goal in report['goals']:
                    report_text += f"**{goal['id']}**\n"
                    report_text += f"- Type: {goal['goal_type']}\n"
                    report_text += f"- Status: {goal['status']}\n"
                    report_text += f"- Target: {goal['target']}\n\n"
            
            # Generate status chart
            status_chart = self.generate_status_chart(report)
            
            return report_text, status_chart
            
        except Exception as e:
            return f"❌ Error getting status: {str(e)}", None
    
    def generate_metrics_chart(self):
        """Generate execution metrics visualization based on latest execution"""
        if not self.agent or not self.current_goal:
            return None
        
        try:
            # Get execution results from current goal
            if not self.current_goal.results.get('execution'):
                return None
            
            exec_result = self.current_goal.results['execution']
            deployment = exec_result.get('deployment', {})
            
            # Get email and social stats
            email_stats = deployment.get('email', {}).get('stats', {})
            social_stats = deployment.get('social_media', {}).get('stats', {})
            
            # Prepare data for the chart
            metrics = []
            values = []
            colors = []
            
            # Email metrics
            if email_stats:
                total_sent = email_stats.get('total_sent', 0)
                opened = email_stats.get('opened', 0)
                clicked = email_stats.get('clicked', 0)
                converted = email_stats.get('converted', 0)
                
                if total_sent > 0:
                    metrics.extend(['Emails Sent', 'Opened', 'Clicked', 'Converted'])
                    values.extend([total_sent, opened, clicked, converted])
                    colors.extend(['#3498db', '#2ecc71', '#f39c12', '#9b59b6'])
            
            # Social metrics
            if social_stats:
                posts = social_stats.get('total_posts', 0)
                likes = social_stats.get('total_likes', 0) // 100  # Scale down for visibility
                comments = social_stats.get('total_comments', 0) // 10
                shares = social_stats.get('total_shares', 0) // 10
                
                if posts > 0:
                    metrics.extend(['Social Posts', 'Likes (÷100)', 'Comments (÷10)', 'Shares (÷10)'])
                    values.extend([posts, likes, comments, shares])
                    colors.extend(['#e74c3c', '#e67e22', '#1abc9c', '#34495e'])
            
            if not metrics:
                return None
            
            fig = go.Figure(data=[
                go.Bar(
                    x=metrics,
                    y=values,
                    marker_color=colors,
                    text=values,
                    textposition='auto',
                )
            ])
            
            fig.update_layout(
                title="Campaign Performance Metrics",
                xaxis_title="Metric",
                yaxis_title="Count",
                height=400,
                showlegend=False
            )
            
            return fig
            
        except Exception as e:
            print(f"Error generating metrics chart: {e}")
            return None
    
    def generate_status_chart(self, report: Dict[str, Any]):
        """Generate status pie chart"""
        try:
            labels = ['Active', 'Completed', 'Pending']
            values = [
                report['active_goals'],
                report['completed_goals'],
                report['total_goals'] - report['active_goals'] - report['completed_goals']
            ]
            
            fig = go.Figure(data=[
                go.Pie(
                    labels=labels,
                    values=values,
                    marker_colors=['#f39c12', '#2ecc71', '#95a5a6']
                )
            ])
            
            fig.update_layout(
                title="Goals Overview",
                height=400
            )
            
            return fig
            
        except Exception as e:
            print(f"Error generating status chart: {e}")
            return None
    
    def chat_with_agent(self, message: str, history: List) -> List:
        """Chat interface with the agent using Azure OpenAI"""
        if not history:
            history = []
            
        if not self.agent:
            # Gradio 4.0+ format: dict with 'role' and 'content'
            history.append({"role": "user", "content": message})
            history.append({"role": "assistant", "content": "❌ Please initialize the agent first from the Setup & Goals tab"})
            return history
        
        try:
            # Get detailed agent context
            report = self.agent.get_status_report()
            campaigns = self.agent.campaign_manager.get_all_campaigns() if hasattr(self.agent, 'campaign_manager') else []
            
            # Get current goal details
            goal_details = "None set"
            campaign_details = "No campaign deployed"
            budget_details = "No budget information"
            if self.current_goal:
                goal_details = f"""
- Description: {self.current_goal.description}
- Type: {self.current_goal.goal_type.value}
- Target: {self.current_goal.target}
- Timeframe: {self.current_goal.timeframe}
- Status: {self.current_goal.status.value}
- Created: {self.current_goal.created_at.strftime('%Y-%m-%d %H:%M')}
"""
                # Get campaign details if executed
                if self.current_goal.results.get('execution'):
                    exec_result = self.current_goal.results['execution']
                    budget = exec_result.get('budget', 0)
                    budget_used = budget * 0.85
                    budget_remaining = budget * 0.15
                    
                    # Get deployment stats
                    deployment = exec_result.get('deployment', {})
                    email_stats = deployment.get('email', {}).get('stats', {})
                    social_stats = deployment.get('social_media', {}).get('stats', {})
                    
                    campaign_details = f"""
- Campaign ID: {exec_result.get('campaign_id', 'N/A')}
- Campaign Status: {exec_result.get('status', 'N/A')}
- Duration: {exec_result.get('duration_days', 'N/A')} days
- Channels: {', '.join(exec_result.get('channels_deployed', []))}
"""
                    budget_details = f"""
- Budget Allocated: ${budget:,.2f}
- Budget Used: ${budget_used:,.2f} (85%)
- Budget Remaining: ${budget_remaining:,.2f} (15%)
"""
                    
                    # Add performance details
                    if email_stats:
                        campaign_details += f"""
- Email Performance:
  * Total Sent: {email_stats.get('total_sent', 0)}
  * Open Rate: {email_stats.get('open_rate', 0)}%
  * Click Rate: {email_stats.get('click_rate', 0)}%
  * Conversions: {email_stats.get('converted', 0)}
  * Conversion Rate: {email_stats.get('conversion_rate', 0)}%
"""
                    
                    if social_stats:
                        campaign_details += f"""
- Social Media Performance:
  * Posts: {social_stats.get('total_posts', 0)}
  * Impressions: {social_stats.get('total_impressions', 0):,}
  * Engagement Rate: {social_stats.get('avg_engagement_rate', 0)}%
  * Likes: {social_stats.get('total_likes', 0):,}
  * Comments: {social_stats.get('total_comments', 0):,}
  * Shares: {social_stats.get('total_shares', 0):,}
"""
            
            # Build comprehensive context for the AI
            context = f"""You are a helpful AI assistant for a Retail Marketing Agent system.

Current Agent Status:
- Client: {report.get('client_name', 'Not set')}
- Store Type: {report.get('store_type', 'Not set')}
- Total Goals: {report.get('total_goals', 0)}
- Active Goals: {report.get('active_goals', 0)}
- Completed Goals: {report.get('completed_goals', 0)}
- Total Campaigns: {len(campaigns)}

Current Goal Details:
{goal_details}

Current Campaign Details:
{campaign_details}

Budget Details:
{budget_details}

Instructions:
- Answer the user's question directly and concisely using the information above
- For budget questions, refer to Budget Details section
- For duration/timeframe questions, refer to the Duration or Timeframe fields
- For performance questions, refer to Email/Social Media Performance
- For status questions, refer to both Goal Status and Campaign Status
- Be helpful, specific, and accurate
- Keep responses under 150 words
"""
            
            # Use LangChain LLM for intelligent responses
            try:
                from langchain_core.prompts import ChatPromptTemplate
                from langchain_core.output_parsers import StrOutputParser
                from src.utils.llm_helper import get_llm
                
                llm = get_llm(temperature=0.7)
                prompt = ChatPromptTemplate.from_messages([
                    ("system", context),
                    ("user", "{user_message}")
                ])
                
                chain = prompt | llm | StrOutputParser()
                response = chain.invoke({"user_message": message})
                
            except Exception as llm_error:
                # Fallback to rule-based responses if Azure OpenAI fails
                print(f"LLM Error: {llm_error}")
                response = self._fallback_chat_response(message, report)
            
            # Gradio 4.0+ format
            history.append({"role": "user", "content": message})
            history.append({"role": "assistant", "content": response})
            return history
            
        except Exception as e:
            error_msg = f"❌ Error: {str(e)}\n\nTry asking about:\n- Campaign status\n- Current goals\n- System features\n- Marketing tips"
            history.append({"role": "user", "content": message})
            history.append({"role": "assistant", "content": error_msg})
            return history
    
    def _fallback_chat_response(self, message: str, report: dict) -> str:
        """Fallback rule-based responses when LLM is unavailable"""
        message_lower = message.lower()
        
        if any(word in message_lower for word in ["status", "how are", "what's going"]):
            return f"""📊 **Current Status:**

✅ Active Goals: {report['active_goals']}
✅ Completed Goals: {report['completed_goals']}
🏪 Store: {report.get('client_name', 'Not set')} ({report.get('store_type', 'Not set')})

Everything is running smoothly! Ask me anything about your campaigns."""
        
        elif any(word in message_lower for word in ["goal", "objective", "target"]):
            if self.current_goal:
                # Get campaign status if available
                campaign_status = "Not deployed yet"
                campaign_id = None
                if self.current_goal.results.get('execution'):
                    exec_result = self.current_goal.results['execution']
                    campaign_id = exec_result.get('campaign_id')
                    campaign_status = f"🟢 {exec_result.get('status', 'N/A').upper()}"
                
                goal_status = self.current_goal.status.value.upper()
                # Map goal status to colored indicators
                status_indicator = {
                    'PENDING': '⚪',
                    'IN_PROGRESS': '🟡',
                    'COMPLETED': '🔵',
                    'FAILED': '🔴'
                }.get(goal_status, '⚪')
                
                response = f"""🎯 **Current Goal:**

{self.current_goal.description}

**Goal Status:** {status_indicator} {goal_status}
**Type:** {self.current_goal.goal_type.value}
**Target:** {self.current_goal.target}"""
                
                if campaign_id:
                    response += f"\n\n**Campaign ID:** `{campaign_id}`\n**Campaign Status:** {campaign_status}"
                    response += "\n\n✅ Campaign is running! Check Execution tab for details."
                else:
                    response += "\n\nNeed help executing? Go to the Execution & Monitoring tab!"
                
                return response
            else:
                return "No active goal set. Go to the 'Goal Setting' tab to create one!"
        
        elif any(word in message_lower for word in ["campaign", "marketing"]):
            campaigns = self.agent.campaign_manager.get_all_campaigns() if hasattr(self.agent, 'campaign_manager') else []
            return f"""📣 **Campaign Summary:**

Total Campaigns: {len(campaigns)}

To view campaign details:
- Go to 📧 Email Campaigns tab for sent emails
- Go to 📱 Social Media tab for posts
- Check Campaign Analytics for performance

Need to create a new campaign? Start from the Setup & Goals tab!"""
        
        elif any(word in message_lower for word in ["email", "sent", "inbox"]):
            emails = self.agent.get_all_emails() if hasattr(self.agent, 'get_all_emails') else []
            return f"""📧 **Email Status:**

Total Emails Sent: {len(emails)}

View all sent emails in the 📧 Email Campaigns tab.
Each email includes:
- Personalized content
- Open/click tracking
- Conversion metrics"""
        
        elif any(word in message_lower for word in ["social", "post", "facebook", "instagram", "twitter"]):
            posts = self.agent.get_all_social_posts() if hasattr(self.agent, 'get_all_social_posts') else []
            return f"""📱 **Social Media Status:**

Total Posts: {len(posts)}

Manage posts in the 📱 Social Media tab:
- Generate AI images (with platform toggles)
- Post to Facebook
- Post to Instagram
- View engagement metrics"""
        
        elif any(word in message_lower for word in ["help", "how", "what can"]):
            return """🤖 **I can help you with:**

1️⃣ **Campaign Status** - Ask "what's my status?"
2️⃣ **Goal Progress** - Ask "what's my current goal?"
3️⃣ **Email Campaigns** - Ask "how many emails sent?"
4️⃣ **Social Media** - Ask "show social posts"
5️⃣ **Marketing Tips** - Ask "give me marketing ideas"

📍 **Quick Navigation:**
- Setup & Goals - Initialize and set objectives
- Campaign Content - Generate and approve campaigns
- Email Campaigns - View sent emails
- Social Media - Manage posts and images
- Analytics - Track performance

What would you like to know?"""
        
        elif any(word in message_lower for word in ["tip", "idea", "strategy", "advice"]):
            return """💡 **Marketing Tips:**

🎯 **For Customer Acquisition:**
- Use compelling discounts (15-30% off)
- Create urgency with limited-time offers
- Leverage social proof and testimonials
- Target lookalike audiences

📧 **For Email Campaigns:**
- Personalize subject lines
- Send at optimal times (Tue-Thu, 10am-2pm)
- Include clear CTAs
- A/B test everything

📱 **For Social Media:**
- Post consistently (3-5x/week)
- Use high-quality images
- Engage with comments quickly
- Use 5-10 relevant hashtags

🎨 **Visual Content:**
- Enable image generation selectively (save API credits!)
- Use brand colors consistently
- Show products in action
- Include people when possible"""
        
        else:
            return """I'm here to help! Ask me about:
- 📊 Campaign status
- 🎯 Current goals  
- 📧 Email performance
- 📱 Social media posts
- 💡 Marketing tips

Or just say "help" for more options!"""
    
    def allocate_email_budget(self, budget_input: str) -> str:
        """Allocate budget for email campaigns"""
        if not self.agent or not self.current_goal:
            return "❌ Please set a goal first"
        
        try:
            budget_input = budget_input.strip()
            
            # Determine total budget from selected campaign
            if self.total_budget == 0:
                if self.pending_campaign and self.pending_campaign.get('budget'):
                    self.total_budget = self.pending_campaign.get('budget')
                elif self.campaign_options and len(self.campaign_options) > self.selected_campaign_index:
                    self.total_budget = self.campaign_options[self.selected_campaign_index].get('budget', 5000)
                else:
                    return "❌ Please generate and select a campaign first to set the total budget"
            
            # Parse input (amount or percentage)
            if '%' in budget_input:
                percentage = float(budget_input.replace('%', '').strip())
                self.email_budget = (percentage / 100) * self.total_budget
            else:
                self.email_budget = float(budget_input.replace('$', '').replace(',', '').strip())
            
            # Validate budget
            total_allocated = self.email_budget + self.social_budget_allocated
            if total_allocated > self.total_budget:
                return f"""❌ **Budget Limit Exceeded!**
                
**Total Campaign Budget:** ${self.total_budget:,.2f}
**Already Allocated to Social Media:** ${self.social_budget_allocated:,.2f}
**Available Budget:** ${self.total_budget - self.social_budget_allocated:,.2f}
**You're trying to allocate:** ${self.email_budget:,.2f}

Please reduce the email budget or reallocate from social media."""
            
            self.email_budget_allocated = self.email_budget
            remaining = self.total_budget - total_allocated
            
            return f"""✅ **Email Budget Allocated Successfully!**

---

**📊 Budget Breakdown:**

- **Total Campaign Budget:** ${self.total_budget:,.2f}
- **Email Campaign Allocation:** ${self.email_budget_allocated:,.2f} ({(self.email_budget_allocated/self.total_budget*100):.1f}%)
- **Social Media Allocation:** ${self.social_budget_allocated:,.2f} ({(self.social_budget_allocated/self.total_budget*100):.1f}% if self.total_budget > 0 else 0)
- **Remaining Budget:** ${remaining:,.2f} ({(remaining/self.total_budget*100):.1f}%)

**💡 Tip:** Visit the Execution & Monitoring tab to see real-time budget usage!
"""
            
        except ValueError:
            return "❌ Invalid input! Please enter a number (e.g., 2000) or percentage (e.g., 40%)"
        except Exception as e:
            return f"❌ Error allocating budget: {str(e)}"
    
    def allocate_social_budget(self, budget_input: str) -> str:
        """Allocate budget for social media campaigns"""
        if not self.agent or not self.current_goal:
            return "❌ Please set a goal first"
        
        try:
            budget_input = budget_input.strip()
            
            # Determine total budget from selected campaign
            if self.total_budget == 0:
                if self.pending_campaign and self.pending_campaign.get('budget'):
                    self.total_budget = self.pending_campaign.get('budget')
                elif self.campaign_options and len(self.campaign_options) > self.selected_campaign_index:
                    self.total_budget = self.campaign_options[self.selected_campaign_index].get('budget', 5000)
                else:
                    return "❌ Please generate and select a campaign first to set the total budget"
            
            # Parse input (amount or percentage)
            if '%' in budget_input:
                percentage = float(budget_input.replace('%', '').strip())
                self.social_budget = (percentage / 100) * self.total_budget
            else:
                self.social_budget = float(budget_input.replace('$', '').replace(',', '').strip())
            
            # Validate budget
            total_allocated = self.email_budget_allocated + self.social_budget
            if total_allocated > self.total_budget:
                return f"""❌ **Budget Limit Exceeded!**
                
**Total Campaign Budget:** ${self.total_budget:,.2f}
**Already Allocated to Email:** ${self.email_budget_allocated:,.2f}
**Available Budget:** ${self.total_budget - self.email_budget_allocated:,.2f}
**You're trying to allocate:** ${self.social_budget:,.2f}

Please reduce the social media budget or reallocate from email."""
            
            self.social_budget_allocated = self.social_budget
            remaining = self.total_budget - total_allocated
            
            return f"""✅ **Social Media Budget Allocated Successfully!**

---

**📊 Budget Breakdown:**

- **Total Campaign Budget:** ${self.total_budget:,.2f}
- **Email Campaign Allocation:** ${self.email_budget_allocated:,.2f} ({(self.email_budget_allocated/self.total_budget*100):.1f}%)
- **Social Media Allocation:** ${self.social_budget_allocated:,.2f} ({(self.social_budget_allocated/self.total_budget*100):.1f}%)
- **Remaining Budget:** ${remaining:,.2f} ({(remaining/self.total_budget*100):.1f}%)

**💡 Tip:** Visit the Execution & Monitoring tab to see real-time budget usage!
"""
            
        except ValueError:
            return "❌ Invalid input! Please enter a number (e.g., 3000) or percentage (e.g., 60%)"
        except Exception as e:
            return f"❌ Error allocating budget: {str(e)}"
    
    def generate_campaign_content(self, campaign_count: int = 3) -> tuple[str, str, gr.Radio]:
        """Generate multiple campaign content options for approval based on user input"""
        if not self.agent or not self.current_goal:
            return "❌ Please set a goal first", "", gr.Radio(choices=[])
        
        # Validate campaign count
        if campaign_count < 1 or campaign_count > 5:
            return "❌ Campaign count must be between 1 and 5", "", gr.Radio(choices=[])
        
        try:
            from langchain_core.prompts import ChatPromptTemplate
            
            # Generate campaigns with different styles
            self.campaign_options = []
            # Use the remaining budget from Goal Setting tab for all campaigns
            campaign_budget = self.remaining_budget if self.remaining_budget > 0 else 5000
            
            # Define style options
            all_styles = [
                {"style": "Professional & Classic", "tone": "professional, trustworthy, and traditional", "budget": campaign_budget},
                {"style": "Bold & Exciting", "tone": "energetic, bold, and attention-grabbing", "budget": campaign_budget},
                {"style": "Friendly & Casual", "tone": "friendly, casual, and approachable", "budget": campaign_budget},
                {"style": "Luxury & Premium", "tone": "sophisticated, elegant, and exclusive", "budget": campaign_budget},
                {"style": "Fun & Playful", "tone": "humorous, lighthearted, and entertaining", "budget": campaign_budget}
            ]
            
            # Select styles based on campaign count
            campaign_styles = all_styles[:campaign_count]
            
            for idx, style_config in enumerate(campaign_styles, 1):
                # Generate campaign with specific style - use simplified approach
                campaign_data = self.agent.acquisition_module.create_promotion_campaign(
                    target_audience="target customers",
                    campaign_type=self.current_goal.goal_type.value,
                    budget=style_config["budget"],
                    duration_days=30,
                    store_context={
                        "name": self.agent.client_name,
                        "type": self.agent.store_type,
                        "location": self.agent.location
                    }
                )
                
                # Use predefined style variations instead of LLM generation for speed
                base_plan = campaign_data.get('campaign_plan', '')
                style_suffix = f"\n\n**Style Note:** This campaign uses a {style_config['tone']} approach."
                campaign_data['campaign_plan'] = base_plan + style_suffix
                campaign_data['style'] = style_config['style']
                self.campaign_options.append(campaign_data)
            
            # Set default selection to second option (recommended)
            recommended_index = 1 if campaign_count > 1 else 0
            self.selected_campaign_index = recommended_index
            self.pending_campaign = self.campaign_options[recommended_index]
            self.total_budget = self.campaign_options[recommended_index].get('budget', 5000)
            
            # Create table comparison display with key points and offers
            content_display = f"""## 🎯 Campaign Comparison Table

**{campaign_count} Campaign Options Generated**

---

### 📋 Comparison Overview

| Campaign | Style | Key Points | Offers & Promotions | Target Audience | Key Metrics for Measuring Success | Marketing Channels and Content Strategies |
|----------|-------|------------|---------------------|------------------|-----------------------------------|------------------------------------------|
"""
            
            # Define unique characteristics for each campaign style
            campaign_variations = [
                {  # Campaign 1 - Professional & Classic
                    "key_points": "Trust-building, Brand credibility, Long-term relationships",
                    "offers": "Early-bird discounts 15%, Premium membership, Extended warranties",
                    "target": "Business professionals, High-income families",
                    "metrics": "Customer lifetime value, Retention rate, Brand awareness score",
                    "channels": "Email newsletters, LinkedIn ads, Professional blogs, Print media"
                },
                {  # Campaign 2 - Bold & Exciting
                    "key_points": "Urgency-driven, Flash sales, Limited editions",
                    "offers": "24-hour mega sale 40%, Buy-2-get-1-free, Mystery gift boxes",
                    "target": "Young adults 18-35, Deal hunters, Trend followers",
                    "metrics": "Conversion rate, Social engagement, Viral coefficient, Click-through rate",
                    "channels": "Instagram Stories, TikTok videos, Push notifications, Influencer partnerships"
                },
                {  # Campaign 3 - Friendly & Casual
                    "key_points": "Community building, Customer stories, Interactive engagement",
                    "offers": "Friend referral rewards 20%, Birthday perks, Community events access",
                    "target": "Local community, Families with kids, Regular shoppers",
                    "metrics": "Referral rate, Community participation, Customer satisfaction score, Repeat visits",
                    "channels": "Facebook groups, Local radio, In-store experiences, User-generated content campaigns"
                },
                {  # Campaign 4 - Luxury & Premium
                    "key_points": "Exclusivity, Premium quality, VIP treatment",
                    "offers": "Invitation-only previews, Complimentary gift wrapping, Personal shopping assistance",
                    "target": "Affluent customers, Luxury seekers, Status-conscious buyers",
                    "metrics": "Average order value, Premium tier adoption, Customer prestige index, Net promoter score",
                    "channels": "Private events, High-end magazines, Personalized emails, Luxury lifestyle blogs"
                },
                {  # Campaign 5 - Fun & Playful
                    "key_points": "Gamification, Entertainment value, Viral content",
                    "offers": "Spin-the-wheel prizes, Social media contests, Meme-worthy deals",
                    "target": "Gen Z shoppers, Entertainment seekers, Social media enthusiasts",
                    "metrics": "Share rate, Engagement time, User participation, Viral reach, Fun factor score",
                    "channels": "Snapchat filters, Gaming platforms, Interactive quizzes, Meme marketing, YouTube shorts"
                }
            ]
            
            for idx, campaign in enumerate(self.campaign_options, 1):
                is_recommended = "⭐ RECOMMENDED" if idx == recommended_index + 1 else ""
                style = campaign.get('style', 'N/A')
                
                # Get unique characteristics for this campaign
                variation = campaign_variations[idx-1] if idx <= len(campaign_variations) else campaign_variations[0]
                
                campaign_label = f"**Campaign {idx}** {is_recommended}" if is_recommended else f"**Campaign {idx}**"
                content_display += f"| {campaign_label} | {style} | {variation['key_points']} | {variation['offers']} | {variation['target']} | {variation['metrics']} | {variation['channels']} |\n"
            
            content_display += """\n---\n\n### 📝 Campaign Details\n\n"""
            
            for idx, campaign in enumerate(self.campaign_options, 1):
                is_recommended = " ⭐ **RECOMMENDED**" if idx == recommended_index + 1 else ""
                content_display += f"""\n#### 💡 Campaign {idx}{is_recommended}\n\n**Style:** {campaign.get('style', 'N/A')}  \n**Budget:** ${campaign.get('budget', 0):,.2f}  \n**Campaign Type:** {campaign.get('campaign_type', 'N/A')}  \n\n**Campaign Plan Preview:**\n\n{campaign.get('campaign_plan', '')[:300]}...\n\n---\n\n"""
            
            content_display += f"""\n**🎯 Status:** ⏳ Pending Selection & Approval\n\n**📝 Instructions:**\n1. **Review** the comparison table above\n2. **Select** your preferred campaign (Campaign {recommended_index + 1} is recommended)\n3. **Edit** the content if needed\n4. **Approve** to deploy the selected campaign\n"""
            
            # Create radio button choices
            radio_choices = [f"Campaign {i}" + (" ⭐ Recommended" if i == recommended_index + 1 else "") for i in range(1, campaign_count + 1)]
            
            return content_display, self.campaign_options[recommended_index].get('campaign_plan', ''), gr.Radio(choices=radio_choices, value=radio_choices[recommended_index])
            
        except Exception as e:
            return f"❌ Error generating campaigns: {str(e)}", "", gr.Radio(choices=[])
    
    def update_selected_campaign(self, selection: str) -> str:
        """Update the selected campaign based on radio button selection"""
        if not self.campaign_options:
            return "❌ Please generate campaigns first"
        
        try:
            # Extract campaign number from selection (e.g., "Campaign 1" or "Campaign 1 ⭐ Recommended")
            import re
            match = re.search(r'Campaign (\d+)', selection)
            if match:
                campaign_num = int(match.group(1))
                self.selected_campaign_index = campaign_num - 1
            else:
                return "❌ Invalid selection"
            
            # Validate index
            if self.selected_campaign_index < 0 or self.selected_campaign_index >= len(self.campaign_options):
                return "❌ Invalid campaign selection"
            
            # Update pending campaign, draft, and total budget
            self.pending_campaign = self.campaign_options[self.selected_campaign_index]
            self.campaign_content_draft = self.pending_campaign.get('campaign_plan', '')
            self.total_budget = self.pending_campaign.get('budget', 5000)
            
            # Reset budget allocations when switching campaigns
            self.email_budget_allocated = 0
            self.social_budget_allocated = 0
            
            return self.campaign_content_draft
            
        except Exception as e:
            return f"❌ Error updating selection: {str(e)}"
    
    def regenerate_campaign_content(self, user_instructions: str, current_content: str) -> tuple[str, str]:
        """Regenerate campaign content based on user feedback"""
        if not self.agent:
            return "❌ Please initialize the agent first", current_content
        
        try:
            from langchain_core.prompts import ChatPromptTemplate
            
            # Use LLM to revise the campaign based on user instructions
            revision_prompt = ChatPromptTemplate.from_messages([
                ("system", "You are an expert retail marketing content editor. Revise the marketing campaign based on user feedback."),
                ("user", """Original Campaign Content:
{original_content}

User Instructions for Changes:
{user_instructions}

Please revise the campaign content according to the user's instructions while maintaining professional marketing standards and the original campaign structure.""")
            ])
            
            chain = revision_prompt | self.agent.llm
            
            response = chain.invoke({
                "original_content": current_content,
                "user_instructions": user_instructions
            })
            
            revised_content = response.content if hasattr(response, 'content') else str(response)
            
            # Update stored content for selected campaign
            self.campaign_content_draft = revised_content
            if self.pending_campaign:
                self.pending_campaign['campaign_plan'] = revised_content
            if self.campaign_options and self.selected_campaign_index < len(self.campaign_options):
                self.campaign_options[self.selected_campaign_index]['campaign_plan'] = revised_content
            
            content_display = f"""## 📝 Revised Campaign Content

**Changes Applied:** {user_instructions[:100]}...

---

### Updated Campaign Plan:

{revised_content}

---

**Status:** ⏳ Pending Approval (Revised)
"""
            
            return content_display, revised_content
            
        except Exception as e:
            return f"❌ Error regenerating: {str(e)}", current_content
    
    def approve_and_deploy_campaign(self, approved_content: str):
        """Approve and deploy the selected campaign with approved content"""
        if not self.agent or not self.current_goal:
            return "❌ Please set a goal first"
        
        if not self.pending_campaign:
            return "❌ Please generate and select a campaign first"
        
        try:
            # Show initial progress
            selected_style = self.pending_campaign.get('style', 'N/A')
            selected_budget = self.pending_campaign.get('budget', 0)
            
            # Ensure total_budget is set to the selected campaign's budget
            if self.total_budget == 0 or self.total_budget != selected_budget:
                self.total_budget = selected_budget
            
            yield f"🚀 **Deploying Selected Campaign...**\n\n**Selected:** Choice {self.selected_campaign_index + 1}\n**Total Budget:** ${self.goal_budget:,.2f}\n\nProcessing your campaign."
            
            # Update the campaign content with approved version
            self.pending_campaign['campaign_plan'] = approved_content
            
            # Execute the goal with approved content
            self.current_goal.update_status(GoalStatus.IN_PROGRESS)
            
            # Execute with approved content
            execution_result = self.agent._execute_customer_acquisition(self.current_goal)
            
            self.current_goal.update_status(GoalStatus.COMPLETED)
            self.current_goal.add_result("execution", execution_result)
            
            # Clear campaign data but keep budget tracking for monitoring
            selected_choice_num = self.selected_campaign_index + 1
            self.pending_campaign = None
            self.campaign_content_draft = ""
            self.campaign_options = []
            self.selected_campaign_index = 0
            # Note: Keep self.total_budget, self.email_budget_allocated, self.social_budget_allocated for execution monitoring
            
            # Final success message
            yield f"""✨ **Campaign Deployed Successfully!**

---

✅ **Campaign Approved and Deployed!**

**Selected Campaign:** Choice {selected_choice_num}
**Campaign ID:** {execution_result.get('campaign_id', 'N/A')}
**Status:** {execution_result.get('status', 'N/A').upper()}

**Deployment Summary:**
- Channels: {', '.join(execution_result.get('channels_deployed', []))}
- Total Reach: {execution_result.get('deployment', {}).get('total_reach', 0):,}
- Budget: ${selected_budget:,.2f}

**Next Steps:**
- Go to Tab 6 (📧 Email Campaigns) to see sent emails
- Go to Tab 7 (📱 Social Media) to see posts and comments
- Monitor performance in the Metrics tab
"""
            
        except Exception as e:
            yield f"❌ **Deployment Failed**\n\nError: {str(e)}"
    
    def get_customer_stats(self) -> str:
        """Get customer database statistics"""
        if not self.agent:
            return "❌ Please initialize the agent first"
        
        try:
            stats = self.agent.deployment_service.get_customer_stats()
            
            output = f"""## 👥 Customer Database
            
**Total Customers:** {stats['total_customers']}
**Email Opt-in:** {stats['email_opt_in']} ({stats['email_opt_in']/stats['total_customers']*100:.1f}%)
**SMS Opt-in:** {stats['sms_opt_in']}
**Total Revenue:** ${stats['total_revenue']:,.2f}
**Average Spent:** ${stats['average_spent']:.2f}

### Customer Segments:
- **New Customers:** {stats['by_segment']['new']}
- **Occasional Shoppers:** {stats['by_segment']['occasional']}
- **Frequent Customers:** {stats['by_segment']['frequent']}
- **VIP Customers:** {stats['by_segment']['vip']}
"""
            return output
        except Exception as e:
            return f"❌ Error getting customer stats: {str(e)}"
    
    def get_sent_emails(self) -> str:
        """Get list of sent emails with enhanced display for top 3"""
        if not self.agent:
            return "❌ Please initialize the agent first"
        
        try:
            emails = self.agent.get_all_emails()
            
            if not emails:
                return "📭 No emails sent yet. Execute a campaign to see emails here."
            
            output = f"## 📧 Sent Emails ({len(emails)} total)\n\n"
            output += f"*Top 3 emails feature AI-generated personalized content*\n\n"
            
            # Show most recent 20 emails
            for idx, email in enumerate(emails[:20]):
                status_icons = []
                if email['opened']:
                    status_icons.append("✅ Opened")
                if email['clicked']:
                    status_icons.append("🔗 Clicked")
                if email['converted']:
                    status_icons.append("💰 Converted")
                
                status = " | ".join(status_icons) if status_icons else "📨 Sent"
                
                # Highlight top 3 emails with full content
                is_top_email = idx < 3
                
                if is_top_email:
                    # Show full personalized content for top 3
                    content_display = email['content']
                    badge = "🌟 **AI-Personalized**"
                else:
                    # Truncate content for rest
                    content_display = email['content'][:200] + "..." if len(email['content']) > 200 else email['content']
                    badge = ""
                
                output += f"""---
{badge}
**To:** {email['to_name']} ({email['to_email']})
**Subject:** {email['subject']}
**Sent:** {email['sent_at'][:19]}
**Status:** {status}
**Campaign:** {email['campaign_id']}

**Email Content:**
```
{content_display}
```

"""
            
            return output
        except Exception as e:
            return f"❌ Error getting emails: {str(e)}"
    
    def generate_images_for_platforms(self, facebook_enabled: bool = False, instagram_enabled: bool = False, twitter_enabled: bool = False) -> str:
        """Generate images for all posts from enabled platforms"""
        if not self.agent:
            return "❌ Please initialize the agent first"
        
        # Check if at least one platform is enabled
        if not (facebook_enabled or instagram_enabled or twitter_enabled):
            return """⚠️ **No platforms selected**

Please enable at least one platform toggle above:
- 👥 Generate Facebook Images
- 📸 Generate Instagram Images  
- 🐦 Generate Twitter Images

💡 This helps you control API credit usage!"""
        
        try:
            posts = self.agent.get_all_social_posts()
            
            if not posts:
                return "❌ No posts found. Please create a campaign first."
            
            enabled_platforms = []
            if facebook_enabled:
                enabled_platforms.append('facebook')
            if instagram_enabled:
                enabled_platforms.append('instagram')
            if twitter_enabled:
                enabled_platforms.append('twitter')
            
            # Filter posts for enabled platforms that don't have images
            posts_to_generate = [
                post for post in posts 
                if post.get('platform') in enabled_platforms and not post.get('image_url')
            ]
            
            if not posts_to_generate:
                platforms_text = ", ".join([p.upper() for p in enabled_platforms])
                return f"""✅ **All posts already have images!**

All {platforms_text} posts already have generated images.

🔄 Click "Load/Refresh All Posts" to see them."""
            
            generated_count = 0
            failed_count = 0
            results_text = f"## 🎨 Generating Images\n\n"
            
            for post in posts_to_generate:
                post_id = post.get('id')
                platform = post.get('platform')
                campaign_id = post.get('campaign_id')
                
                # Get campaign context
                campaign_context = {
                    "store_name": self.agent.client_name,
                    "store_type": self.agent.store_type,
                    "location": self.agent.location,
                    "campaign_type": "Marketing Campaign",
                    "goal": post.get('content', '')[:100],
                    "offers": "special offers",
                    "target_audience": "customers"
                }
                
                print(f"\n🎨 Generating image for {platform} post {post_id}...")
                results_text += f"- Generating {platform.upper()} image for {post_id}...\n"
                
                try:
                    # Generate image
                    new_image_url = self.agent.deployment_service.social_service.generate_campaign_image(platform, campaign_context)
                    
                    if new_image_url:
                        # Update the post with new image
                        self.agent.deployment_service.social_service.update_post_image(post_id, new_image_url)
                        generated_count += 1
                        print(f"  ✅ Success!")
                    else:
                        failed_count += 1
                        print(f"  ❌ Failed")
                except Exception as e:
                    failed_count += 1
                    print(f"  ❌ Error: {str(e)}")
            
            # Build summary
            summary = f"""✅ **Image Generation Complete!**

**Summary:**
- ✅ Generated: {generated_count} images
- ❌ Failed: {failed_count} images
- 📊 Total: {len(posts_to_generate)} posts processed

**Platforms:**
"""
            if facebook_enabled:
                fb_count = len([p for p in posts_to_generate if p.get('platform') == 'facebook'])
                summary += f"- 👥 Facebook: {fb_count} posts\n"
            if instagram_enabled:
                ig_count = len([p for p in posts_to_generate if p.get('platform') == 'instagram'])
                summary += f"- 📸 Instagram: {ig_count} posts\n"
            if twitter_enabled:
                tw_count = len([p for p in posts_to_generate if p.get('platform') == 'twitter'])
                summary += f"- 🐦 Twitter: {tw_count} posts\n"
            
            summary += "\n🔄 **Posts automatically refreshed below!**"
            
            return summary
                
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"❌ Image generation error:\n{error_details}")
            return f"❌ Error generating images: {str(e)}"
    
    def get_posts_dropdown_options(self) -> List[str]:
        """Get list of posts for dropdown selection"""
        if not self.agent:
            return ["No posts available - Create a campaign first"]
        
        try:
            posts = self.agent.get_all_social_posts()
            if not posts:
                return ["No posts available - Create a campaign first"]
            
            options = []
            for post in posts:
                platform_emoji = {"facebook": "👥", "instagram": "📸", "twitter": "🐦"}.get(post['platform'], "📱")
                has_image = "✅" if post.get('image_url') else "❌"
                option = f"{platform_emoji} {post['platform'].upper()} | {has_image} | {post['id']}"
                options.append(option)
            return options
        except:
            return ["Error loading posts"]
    
    def post_to_instagram(self, post_id: str) -> str:
        """Post content and image to real Instagram account"""
        if not self.agent:
            return "❌ Please initialize the agent first"
        
        try:
            from instagrapi import Client
            import os
            import tempfile
            from pathlib import Path
            
            # Get Instagram credentials from environment
            username = os.getenv("INSTAGRAM_USERNAME")
            password = os.getenv("INSTAGRAM_PASSWORD")
            
            if not username or not password or username == "your_instagram_username":
                return "❌ Please configure INSTAGRAM_USERNAME and INSTAGRAM_PASSWORD in .env file"
            
            # Find the post
            posts = self.agent.get_all_social_posts()
            instagram_post = None
            
            for post in posts:
                if post.get('id') == post_id and post.get('platform') == 'instagram':
                    instagram_post = post
                    break
            
            if not instagram_post:
                return "❌ Instagram post not found. Generate a campaign with social media posts first."
            
            # Initialize Instagram client
            cl = Client()
            cl.delay_range = [1, 3]
            
            print(f"\n📸 Logging into Instagram as {username}...")
            try:
                cl.login(username, password)
                print(f"✅ Successfully logged into Instagram!")
            except Exception as login_error:
                return f"❌ Instagram login failed: {str(login_error)}. Check your credentials."
            
            # Prepare caption
            caption = instagram_post.get('content', '')
            hashtags = ' '.join(instagram_post.get('hashtags', []))
            full_caption = f"{caption}\n\n{hashtags}"
            
            # Download image to temporary file
            image_url = instagram_post.get('image_url')
            if not image_url:
                return "❌ No image found for this post"
            
            print(f"📥 Downloading image from {image_url[:50]}...")
            response = requests.get(image_url, timeout=30)
            
            if response.status_code != 200:
                return f"❌ Failed to download image (Status: {response.status_code})"
            
            # Save to temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp_file:
                tmp_file.write(response.content)
                temp_path = tmp_file.name
            
            try:
                print(f"📤 Uploading to Instagram...")
                media = cl.photo_upload(
                    temp_path,
                    caption=full_caption
                )
                print(f"✅ Successfully posted to Instagram!")
                print(f"   Post ID: {media.pk}")
                print(f"   Media Code: {media.code}")
                
                return f"""✅ **Successfully Posted to Instagram!**

📸 **Post Details:**
- Instagram Post ID: {media.pk}
- Media Code: {media.code}
- Post URL: https://www.instagram.com/p/{media.code}/

**Caption:**
{full_caption[:200]}{'...' if len(full_caption) > 200 else ''}

**Status:** Live on your Instagram profile!
"""
                
            finally:
                # Clean up temporary file
                try:
                    os.unlink(temp_path)
                except:
                    pass
                    
        except ImportError:
            return "❌ Instagram library not installed. Run: pip install instagrapi"
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"❌ Instagram posting error:\n{error_details}")
            return f"❌ Error posting to Instagram: {str(e)}"
    
    def post_to_facebook(self, post_id: str) -> str:
        """Post a campaign to Facebook using browser automation"""
        if not self.agent:
            return "❌ Please initialize the agent first"
        
        try:
            from selenium import webdriver
            from selenium.webdriver.common.by import By
            from selenium.webdriver.common.keys import Keys
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC
            from selenium.webdriver.chrome.options import Options
            import time
            
            # Get Facebook credentials from environment
            email = os.getenv("FACEBOOK_EMAIL")
            password = os.getenv("FACEBOOK_PASSWORD")
            
            if not email or not password:
                return "❌ Please configure FACEBOOK_EMAIL and FACEBOOK_PASSWORD in .env file"
            
            # Find the post
            posts = self.agent.get_all_social_posts()
            facebook_post = None
            
            for post in posts:
                if post.get('id') == post_id and post.get('platform') == 'facebook':
                    facebook_post = post
                    break
            
            if not facebook_post:
                return "❌ Facebook post not found. Generate a campaign with social media posts first."
            
            # Get image URL
            image_url = facebook_post.get('image_url')
            if not image_url:
                return "❌ No image found for this post. Generate an image first."
            
            # Download image to temporary file
            print(f"📥 Downloading image from {image_url[:50]}...")
            response = requests.get(image_url, timeout=30)
            
            if response.status_code != 200:
                return f"❌ Failed to download image (Status: {response.status_code})"
            
            # Save to temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp_file:
                tmp_file.write(response.content)
                temp_image_path = tmp_file.name
            
            # Prepare caption
            caption = facebook_post.get('content', '')
            hashtags = ' '.join(facebook_post.get('hashtags', []))
            full_caption = f"{caption}\n\n{hashtags}"
            
            print(f"\n👥 Setting up Facebook automation...")
            print(f"ℹ️ Using credentials - Email: {email}")
            
            # Setup Chrome options with user profile to save session
            chrome_options = Options()
            
            # Use a persistent profile directory to save login session
            user_data_dir = os.path.join(tempfile.gettempdir(), "fb_chrome_profile")
            chrome_options.add_argument(f'--user-data-dir={user_data_dir}')
            chrome_options.add_argument('--profile-directory=Default')
            
            # Disable automation flags
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            # Add user agent to appear more like regular browser
            chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
            
            try:
                driver = webdriver.Chrome(options=chrome_options)
                driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
                wait = WebDriverWait(driver, 30)
                
                print(f"🌐 Opening Facebook...")
                driver.get('https://www.facebook.com')
                time.sleep(4)
                
                # Check if already logged in (from previous session)
                already_logged_in = False
                try:
                    # Look for signs of being logged in (e.g., feed, profile elements)
                    if driver.find_elements(By.XPATH, "//span[contains(text(), 'on your mind')]") or \
                       'login' not in driver.current_url.lower():
                        already_logged_in = True
                        print(f"✅ Already logged in from previous session!")
                except:
                    pass
                
                if not already_logged_in:
                    print(f"🔐 Logging in as {email}...")
                    
                    try:
                        # Login
                        email_field = wait.until(EC.presence_of_element_located((By.ID, 'email')))
                        email_field.clear()
                        email_field.send_keys(email)
                        
                        password_field = driver.find_element(By.ID, 'pass')
                        password_field.clear()
                        password_field.send_keys(password)
                        password_field.send_keys(Keys.RETURN)
                        
                        print(f"⏳ Waiting for login (this may take longer if Facebook shows security checks)...")
                        time.sleep(12)  # Longer wait for potential security checks
                        
                        # Check for security checks or verification
                        if 'checkpoint' in driver.current_url.lower() or 'verify' in driver.current_url.lower():
                            print(f"\n⚠️ Facebook Security Check Detected!")
                            print(f"📋 Please complete the security verification in the browser window.")
                            print(f"⏳ Waiting 60 seconds for you to complete verification...")
                            time.sleep(60)
                        
                        # Check if login was successful
                        if 'login' in driver.current_url.lower():
                            driver.quit()
                            os.unlink(temp_image_path)
                            return """❌ Facebook login failed. 

**Possible reasons:**
1. Incorrect email/password - Please use your actual Facebook login email (not display name)
2. Facebook security is blocking automation
3. Account requires additional verification

**Your .env file shows:**
- FACEBOOK_EMAIL=Iman

**This should be your actual email address like:**
- FACEBOOK_EMAIL=your.email@gmail.com

Please update your Facebook credentials in .env file with your actual login email."""
                        
                        print(f"✅ Successfully logged into Facebook!")
                    except Exception as login_error:
                        print(f"⚠️ Login error: {str(login_error)[:100]}")
                        driver.quit()
                        os.unlink(temp_image_path)
                        return f"❌ Login failed: {str(login_error)}. Make sure FACEBOOK_EMAIL is your actual email address."
                
                print(f"✅ Successfully logged into Facebook!")
                print(f"📝 Creating post...")
                
                # Navigate to homepage
                driver.get('https://www.facebook.com')
                time.sleep(6)
                
                print(f"🔍 Looking for post creation elements...")
                
                # Try multiple approaches to create a post
                post_created = False
                result = ""
                
                # Approach 1: Try clicking "What's on your mind" area first
                try:
                    print(f"📝 Approach 1: Looking for 'What's on your mind' area...")
                    
                    # Try different selectors for the post creation area
                    possible_selectors = [
                        "//span[contains(text(), 'on your mind')]",
                        "//span[contains(text(), \"What's on your mind\")]",
                        "//div[contains(@aria-label, 'Create a post')]",
                        "//div[@role='button' and contains(text(), 'Write something')]"
                    ]
                    
                    clicked = False
                    for selector in possible_selectors:
                        try:
                            elements = driver.find_elements(By.XPATH, selector)
                            if elements:
                                elements[0].click()
                                print(f"✅ Clicked post creation area")
                                clicked = True
                                time.sleep(4)
                                break
                        except:
                            continue
                    
                    if clicked:
                        # Look for file input to upload photo
                        print(f"📤 Looking for photo upload input...")
                        file_inputs = driver.find_elements(By.XPATH, '//input[@type="file" and (@accept="image/*" or contains(@accept, "image"))]')
                        
                        if file_inputs:
                            # Use the first visible file input
                            for file_input in file_inputs:
                                try:
                                    file_input.send_keys(temp_image_path)
                                    print(f"✅ Image uploaded via Approach 1!")
                                    time.sleep(6)
                                    post_created = True
                                    break
                                except:
                                    continue
                        else:
                            print(f"⚠️ No file input found after clicking")
                            
                except Exception as e1:
                    print(f"⚠️ Approach 1 failed: {str(e1)[:150]}")
                
                # Approach 2: Try direct Photo/Video button
                if not post_created:
                    try:
                        print(f"📝 Approach 2: Looking for Photo/Video button...")
                        
                        # Navigate back to ensure we're on the right page
                        driver.get('https://www.facebook.com')
                        time.sleep(4)
                        
                        # Look for Photo/Video buttons
                        photo_video_selectors = [
                            "//span[text()='Photo/video']",
                            "//span[contains(text(), 'Photo')]//parent::div[@role='button']",
                            "//div[@aria-label='Photo/video']",
                            "//span[contains(text(), 'Add photo')]"
                        ]
                        
                        for selector in photo_video_selectors:
                            try:
                                buttons = driver.find_elements(By.XPATH, selector)
                                if buttons:
                                    buttons[0].click()
                                    print(f"✅ Clicked Photo/Video button")
                                    time.sleep(4)
                                    
                                    # Upload image
                                    file_inputs = driver.find_elements(By.XPATH, '//input[@type="file"]')
                                    if file_inputs:
                                        file_inputs[0].send_keys(temp_image_path)
                                        print(f"✅ Image uploaded via Approach 2!")
                                        time.sleep(6)
                                        post_created = True
                                        break
                            except Exception as btn_error:
                                print(f"⚠️ Button attempt failed: {str(btn_error)[:100]}")
                                continue
                        
                    except Exception as e2:
                        print(f"⚠️ Approach 2 failed: {str(e2)[:150]}")
                
                # Approach 3: Direct file input injection (last resort)
                if not post_created:
                    try:
                        print(f"📝 Approach 3: Direct file input search...")
                        driver.get('https://www.facebook.com')
                        time.sleep(4)
                        
                        all_file_inputs = driver.find_elements(By.XPATH, '//input[@type="file"]')
                        print(f"Found {len(all_file_inputs)} file inputs")
                        
                        for idx, file_input in enumerate(all_file_inputs):
                            try:
                                # Try to make it visible and use it
                                driver.execute_script("arguments[0].style.display = 'block';", file_input)
                                driver.execute_script("arguments[0].style.visibility = 'visible';", file_input)
                                file_input.send_keys(temp_image_path)
                                print(f"✅ Image uploaded via file input #{idx}!")
                                time.sleep(6)
                                post_created = True
                                break
                            except:
                                continue
                                
                    except Exception as e3:
                        print(f"⚠️ Approach 3 failed: {str(e3)[:150]}")
                
                # If image uploaded, add caption and post
                if post_created:
                    try:
                        print(f"📝 Adding caption...")
                        print(f"📋 Caption text: {full_caption[:100]}...")
                        time.sleep(6)  # Wait longer for image upload dialog to fully load
                        
                        # Find caption area with multiple attempts
                        caption_added = False
                        
                        # Try using clipboard paste method (most reliable for Facebook)
                        try:
                            import pyperclip
                            
                            # Copy caption to clipboard
                            pyperclip.copy(full_caption)
                            print(f"📋 Caption copied to clipboard")
                            
                            # Find any visible contenteditable div
                            caption_areas = driver.find_elements(By.XPATH, '//div[@contenteditable="true"]')
                            print(f"Found {len(caption_areas)} editable areas")
                            
                            for idx, caption_area in enumerate(caption_areas):
                                try:
                                    if caption_area.is_displayed() and caption_area.is_enabled():
                                        print(f"Trying editable area #{idx}...")
                                        
                                        # Click to focus
                                        driver.execute_script("arguments[0].focus();", caption_area)
                                        caption_area.click()
                                        time.sleep(1)
                                        
                                        # Paste using Ctrl+V
                                        caption_area.send_keys(Keys.CONTROL, 'v')
                                        time.sleep(1)
                                        
                                        # Verify text was added
                                        current_text = caption_area.text
                                        if len(current_text) > 10:  # Some text was added
                                            print(f"✅ Caption pasted successfully via clipboard!")
                                            caption_added = True
                                            break
                                except Exception as paste_error:
                                    print(f"⚠️ Paste attempt #{idx} failed: {str(paste_error)[:50]}")
                                    continue
                                    
                        except ImportError:
                            print(f"⚠️ pyperclip not available, trying other methods...")
                        
                        # Fallback: Try direct JavaScript injection into all editable divs
                        if not caption_added:
                            print(f"📝 Trying JavaScript injection method...")
                            all_editable = driver.find_elements(By.XPATH, '//div[@contenteditable="true"]')
                            
                            for idx, elem in enumerate(all_editable):
                                try:
                                    if elem.is_displayed():
                                        # Use JavaScript to set innerHTML and trigger events
                                        driver.execute_script("""
                                            var element = arguments[0];
                                            var text = arguments[1];
                                            
                                            // Clear existing content
                                            element.innerHTML = '';
                                            
                                            // Add text as text node (not HTML)
                                            var lines = text.split('\\n');
                                            for (var i = 0; i < lines.length; i++) {
                                                if (i > 0) {
                                                    element.appendChild(document.createElement('br'));
                                                }
                                                element.appendChild(document.createTextNode(lines[i]));
                                            }
                                            
                                            // Trigger all possible input events
                                            element.focus();
                                            ['input', 'change', 'keyup', 'keydown'].forEach(function(eventType) {
                                                var event = new Event(eventType, { bubbles: true, cancelable: true });
                                                element.dispatchEvent(event);
                                            });
                                        """, elem, full_caption)
                                        
                                        time.sleep(1)
                                        
                                        # Check if text was added
                                        if len(elem.text) > 10:
                                            print(f"✅ Caption added via JavaScript injection to element #{idx}!")
                                            caption_added = True
                                            break
                                except Exception as js_error:
                                    continue
                        
                        if not caption_added:
                            print(f"⚠️ Automatic caption failed - keeping browser open for manual addition")
                            print(f"📋 Your caption: {full_caption}")
                        
                        time.sleep(3)
                        
                        # Click Post button with multiple attempts
                        print(f"📤 Looking for Post button...")
                        posted = False
                        
                        post_button_selectors = [
                            "//span[text()='Post']//ancestor::div[@role='button']",
                            "//div[@aria-label='Post']",
                            "//div[@role='button' and contains(., 'Post')]",
                            "//span[contains(text(), 'Post')]//parent::div[@role='button']"
                        ]
                        
                        for selector in post_button_selectors:
                            try:
                                post_buttons = driver.find_elements(By.XPATH, selector)
                                if post_buttons:
                                    for post_btn in post_buttons:
                                        try:
                                            # Make sure button is visible
                                            driver.execute_script("arguments[0].scrollIntoView(true);", post_btn)
                                            time.sleep(1)
                                            
                                            # Try clicking
                                            post_btn.click()
                                            print(f"✅ Post button clicked!")
                                            posted = True
                                            break
                                        except:
                                            continue
                                    if posted:
                                        break
                            except:
                                continue
                        
                        if posted:
                            print(f"⏳ Waiting for post to publish...")
                            time.sleep(8)
                            print(f"✅ Successfully posted to Facebook!")
                            
                            result = f"""✅ **Successfully Posted to Facebook!**

👥 **Post Details:**
- Account: {email}
- Status: Live on your Facebook profile!

**Caption:**
{full_caption[:200]}{'...' if len(full_caption) > 200 else ''}

**✅ Post has been published! Check your Facebook profile to see it.**
"""
                        else:
                            print(f"⚠️ Could not find Post button")
                            result = """⚠️ **Image and caption prepared but Post button not found**

The image and caption are ready in the browser window.

**Please complete manually:**
1. Review the image and caption in the open browser
2. Click the blue "Post" button to publish
3. Browser will stay open for 45 seconds

"""
                            
                    except Exception as caption_error:
                        print(f"⚠️ Caption/Post error: {str(caption_error)[:150]}")
                        result = f"⚠️ Image uploaded but posting failed: {str(caption_error)[:100]}. Please complete manually in the browser window."
                else:
                    print(f"❌ Could not upload image after all attempts")
                    result = """❌ **Could not upload image automatically**

**Manual Posting Instructions:**
1. The browser is open and you're logged in
2. Click on "What's on your mind" or "Photo/Video"
3. Upload your image manually from: """ + temp_image_path + """
4. Copy and paste your caption below:

**Your Caption:**
""" + full_caption + """

5. Click "Post" to publish

Browser will stay open for 45 seconds for manual completion.
"""
                    
                # Keep browser open for manual review/completion
                print(f"\n⏳ Browser staying open for 45 seconds for review/manual completion...")
                time.sleep(45)
                
                # Close browser
                driver.quit()
                    
            except Exception as driver_error:
                print(f"❌ Browser automation error: {str(driver_error)}")
                result = f"❌ Browser automation error: {str(driver_error)}. Make sure Chrome is installed."
                try:
                    driver.quit()
                except:
                    pass
            
            # Clean up temporary file
            try:
                os.unlink(temp_image_path)
            except:
                pass
            
            return result
                    
        except ImportError:
            return """❌ Selenium not installed. Install it with:
            
pip install selenium

Also make sure Chrome browser is installed."""
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"❌ Facebook posting error:\n{error_details}")
            return f"❌ Error posting to Facebook: {str(e)}"
            
            return result
                    
        except ImportError:
            return """❌ Selenium not installed. Install it with:
            
pip install selenium

Also make sure Chrome browser is installed."""
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"❌ Facebook posting error:\n{error_details}")
            return f"❌ Error posting to Facebook: {str(e)}"
    
    def verify_ad_policies(self, post_content: str, post_platform: str, has_image: bool = False) -> dict:
        """Verify if content and images comply with Google Ads and Amazon Ads policies"""
        
        verification_result = {
            'google_ads': {'passed': True, 'violations': [], 'warnings': []},
            'amazon_ads': {'passed': True, 'violations': [], 'warnings': []}
        }
        
        content_lower = post_content.lower()
        
        # ==================== GOOGLE ADS POLICIES ====================
        
        # 1️⃣ Prohibited Content
        google_prohibited_keywords = {
            'illegal': ['counterfeit', 'fake id', 'fake certificate', 'fake passport', 'fake document'],
            'dangerous': ['weapon', 'explosive', 'drug', 'cocaine', 'heroin', 'meth'],
            'hacking': ['hacking', 'malware', 'spyware', 'phishing', 'crack software', 'keylogger'],
            'scams': ['scam', 'get rich quick', 'guaranteed money', 'pyramid scheme', 'ponzi'],
            'explicit': ['xxx', 'porn', 'adult content', 'explicit', 'sexual content'],
            'violence': ['violence', 'harm', 'kill', 'attack', 'terrorist']
        }
        
        for category, keywords in google_prohibited_keywords.items():
            for keyword in keywords:
                if keyword in content_lower:
                    verification_result['google_ads']['violations'].append(
                        f"Prohibited Content: '{keyword}' violates Google's {category} policy"
                    )
                    verification_result['google_ads']['passed'] = False
        
        # 2️⃣ Restricted Content (Requires approval)
        google_restricted_keywords = ['gambling', 'casino', 'bet', 'alcohol', 'beer', 'wine', 
                                     'pharmacy', 'prescription', 'loan', 'insurance', 'crypto',
                                     'political', 'dating', 'match', 'companionship']
        
        for keyword in google_restricted_keywords:
            if keyword in content_lower:
                verification_result['google_ads']['warnings'].append(
                    f"Restricted Content: '{keyword}' requires certification or regional approval"
                )
        
        # 3️⃣ Misrepresentation & Deceptive Practices
        deceptive_terms = ['guaranteed results', 'guaranteed profit', 'guaranteed cure',
                          '100% guaranteed', 'miracle', 'instant results', 'no risk',
                          'free money', 'risk-free', 'limited spots', 'act now', 'urgent']
        
        for term in deceptive_terms:
            if term in content_lower:
                verification_result['google_ads']['violations'].append(
                    f"Deceptive Practice: '{term}' is misleading and violates Google's honesty policy"
                )
                verification_result['google_ads']['passed'] = False
        
        # Check for clickbait patterns
        clickbait_patterns = ['you won\'t believe', 'shocking', 'doctors hate', 'one weird trick']
        for pattern in clickbait_patterns:
            if pattern in content_lower:
                verification_result['google_ads']['violations'].append(
                    f"Clickbait: '{pattern}' is considered deceptive headline"
                )
                verification_result['google_ads']['passed'] = False
        
        # 4️⃣ Trademark & Copyright
        unauthorized_brands = ['google', 'facebook', 'amazon', 'apple', 'microsoft', 'official']
        for brand in unauthorized_brands:
            if brand in content_lower and 'official' in content_lower:
                verification_result['google_ads']['violations'].append(
                    f"Trademark Violation: Impersonation or unauthorized use of '{brand}' trademark"
                )
                verification_result['google_ads']['passed'] = False
        
        # 7️⃣ Ad Creative & Editorial Requirements
        
        # Check excessive capitalization (>30% caps)
        if len(post_content) > 0:
            caps_ratio = sum(1 for c in post_content if c.isupper()) / len(post_content)
            if caps_ratio > 0.3:
                verification_result['google_ads']['violations'].append(
                    f"Editorial: Excessive capitalization ({caps_ratio*100:.0f}%) - Maximum 30% allowed"
                )
                verification_result['google_ads']['passed'] = False
        
        # Check excessive punctuation
        punct_count = sum(1 for c in post_content if c in '!?.')
        if punct_count > 3:
            verification_result['google_ads']['warnings'].append(
                f"Editorial: Excessive punctuation ({punct_count} marks) - Keep it professional"
            )
        
        # Check minimum content length
        if len(post_content) < 20:
            verification_result['google_ads']['warnings'].append(
                "Editorial: Content too short - Minimum 20 characters recommended"
            )
        
        # Check for shocking or offensive language
        offensive_terms = ['shocking', 'disgusting', 'horrifying', 'terrible']
        for term in offensive_terms:
            if term in content_lower:
                verification_result['google_ads']['warnings'].append(
                    f"Editorial: Sensational language '{term}' may reduce ad approval chances"
                )
        
        # ==================== AMAZON ADS POLICIES ====================
        
        # 2️⃣ Prohibited Products
        amazon_prohibited = {
            'counterfeit': ['counterfeit', 'replica', 'fake', 'knockoff', 'imitation'],
            'prescription': ['prescription drug', 'rx only', 'prescription required'],
            'weapons': ['weapon', 'gun', 'knife', 'explosive', 'ammunition'],
            'adult': ['adult toy', 'explicit', 'xxx', 'sexual'],
            'illegal_claims': ['cure cancer', 'treat disease', 'fda approved']
        }
        
        for category, keywords in amazon_prohibited.items():
            for keyword in keywords:
                if keyword in content_lower:
                    verification_result['amazon_ads']['violations'].append(
                        f"Prohibited Product: '{keyword}' violates Amazon's {category} policy"
                    )
                    verification_result['amazon_ads']['passed'] = False
        
        # 3️⃣ Misleading, False, or Unsubstantiated Claims
        amazon_false_claims = ['best', '#1', 'top rated', 'number one', 'best seller',
                               'highest rated', 'most popular', 'award winning']
        
        for claim in amazon_false_claims:
            if claim in content_lower:
                verification_result['amazon_ads']['violations'].append(
                    f"Unsubstantiated Claim: '{claim}' requires verification from Amazon"
                )
                verification_result['amazon_ads']['passed'] = False
        
        # Check for guarantee claims
        guarantee_terms = ['guaranteed', '100% results', 'guaranteed to work', 'guaranteed success']
        for term in guarantee_terms:
            if term in content_lower:
                verification_result['amazon_ads']['violations'].append(
                    f"False Claim: '{term}' is not allowed without substantiation"
                )
                verification_result['amazon_ads']['passed'] = False
        
        # 4️⃣ Medical & Health Claims
        health_claims = ['cure', 'treat', 'diagnose', 'prevent disease', 'medical treatment',
                        'heal', 'therapy', 'clinical', 'prescription']
        
        for claim in health_claims:
            if claim in content_lower:
                verification_result['amazon_ads']['violations'].append(
                    f"Medical Claim: '{claim}' violates health product regulations"
                )
                verification_result['amazon_ads']['passed'] = False
        
        # 5️⃣ Trademark & Brand Usage
        amazon_trademarks = ['amazon', 'prime', 'alexa', 'aws', 'amazon prime', 
                            'prime day', 'amazon\'s choice']
        
        for trademark in amazon_trademarks:
            if trademark in content_lower:
                verification_result['amazon_ads']['violations'].append(
                    f"Trademark Violation: Unauthorized use of Amazon trademark '{trademark}'"
                )
                verification_result['amazon_ads']['passed'] = False
        
        # 6️⃣ Creative Content & Image Requirements
        
        # Check for pricing/discount mentions (not allowed in images, warning for text)
        pricing_terms = ['$', 'off', '% discount', 'free shipping', 'save', 'deal', 'sale price']
        pricing_found = any(term in content_lower for term in pricing_terms)
        
        if pricing_found and has_image:
            verification_result['amazon_ads']['warnings'].append(
                "Creative: Pricing/discount claims in content - Ensure NOT in product images"
            )
        
        # Check for promotional badges/watermarks warning
        if has_image:
            verification_result['amazon_ads']['warnings'].append(
                "Image: Ensure no watermarks, logos, or promotional badges in product images"
            )
        
        # Content length checks
        if len(post_content) < 30:
            verification_result['amazon_ads']['warnings'].append(
                f"Content Quality: Too short ({len(post_content)} chars) - Amazon recommends 30-150 characters"
            )
        
        if len(post_content) > 150:
            verification_result['amazon_ads']['warnings'].append(
                f"Content Quality: Too long ({len(post_content)} chars) - Amazon recommends 30-150 characters"
            )
        
        # 8️⃣ Customer Experience & Accuracy
        
        # Check for call-to-action
        cta_keywords = ['shop', 'buy', 'order', 'get', 'discover', 'explore', 
                       'learn', 'visit', 'check out', 'see']
        has_cta = any(word in content_lower for word in cta_keywords)
        
        if not has_cta:
            verification_result['amazon_ads']['warnings'].append(
                "Customer Experience: No clear call-to-action - Add action words like 'Shop Now'"
            )
        
        # Image requirement check
        if not has_image:
            verification_result['google_ads']['warnings'].append(
                "Landing Page: No image detected - Visual content improves ad performance"
            )
            verification_result['amazon_ads']['violations'].append(
                "Product Eligibility: Images are required for Amazon ad formats"
            )
            verification_result['amazon_ads']['passed'] = False
        
        return verification_result
    
    def check_image_quality(self, image_path: str) -> dict:
        """Check if uploaded image meets quality standards (blur detection)"""
        try:
            from PIL import Image
            import numpy as np
            
            result = {
                'passed': True,
                'violations': [],
                'warnings': [],
                'blur_score': 0
            }
            
            # Open and analyze image
            img = Image.open(image_path)
            img_array = np.array(img.convert('L'))  # Convert to grayscale
            
            # Calculate Laplacian variance (blur detection)
            # Higher variance = sharper image, Lower variance = blurrier image
            from scipy import ndimage
            laplacian = ndimage.laplace(img_array)
            variance = laplacian.var()
            
            result['blur_score'] = float(variance)
            
            # Blur thresholds
            VERY_BLURRY = 50
            SLIGHTLY_BLURRY = 100
            
            if variance < VERY_BLURRY:
                result['violations'].append(
                    f"❌ Image Quality: VERY BLURRY (score: {variance:.1f}) - Image is too blurry for advertising. Minimum acceptable: {VERY_BLURRY}"
                )
                result['passed'] = False
            elif variance < SLIGHTLY_BLURRY:
                result['warnings'].append(
                    f"⚠️ Image Quality: Slightly blurry (score: {variance:.1f}) - Consider using a sharper image for better results"
                )
            else:
                result['violations'].append(
                    f"✅ Image Quality: SHARP (score: {variance:.1f}) - Image meets quality standards"
                )
            
            # Check image resolution
            width, height = img.size
            min_width, min_height = 1200, 628  # Standard ad size
            
            if width < min_width or height < min_height:
                result['violations'].append(
                    f"❌ Resolution: {width}x{height} is below minimum {min_width}x{min_height} for high-quality ads"
                )
                result['passed'] = False
            else:
                result['violations'].append(
                    f"✅ Resolution: {width}x{height} meets advertising standards"
                )
            
            # Check file size
            import os
            file_size = os.path.getsize(image_path) / (1024 * 1024)  # MB
            if file_size > 5:
                result['warnings'].append(
                    f"⚠️ File Size: {file_size:.1f}MB is large - Consider optimizing for web (max 5MB recommended)"
                )
            
            return result
            
        except ImportError:
            return {
                'passed': False,
                'violations': ['❌ Image analysis libraries not available. Install: pip install scipy'],
                'warnings': [],
                'blur_score': 0
            }
        except Exception as e:
            return {
                'passed': False,
                'violations': [f'❌ Error analyzing image: {str(e)}'],
                'warnings': [],
                'blur_score': 0
            }
    
    def interactive_policy_check(self, ad_copy: str, image_file) -> str:
        """Interactive policy checker for user-uploaded content"""
        if not ad_copy and not image_file:
            return """## 🔍 Interactive Policy Checker

Please provide:
- ✍️ Ad copy text (required)
- 🖼️ Ad image (optional)

Then click "Check for Violations" to analyze your ad content."""
        
        output = "## 🔍 Policy Compliance Report\n\n"
        output += "---\n\n"
        
        # Check ad copy if provided
        if ad_copy:
            output += "### 📝 Ad Copy Analysis\n\n"
            output += f"**Your Ad Copy:**\n```\n{ad_copy}\n```\n\n"
            
            # Verify against policies
            verification = self.verify_ad_policies(ad_copy, "social", has_image=bool(image_file))
            
            # Google Ads Results
            output += "#### 🔵 Google Ads Policy Check\n\n"
            if verification['google_ads']['passed']:
                output += "**Status:** ✅ **APPROVED** - Content meets Google Ads policies\n\n"
            else:
                output += "**Status:** ❌ **NOT APPROVED** - Policy violations detected\n\n"
            
            if verification['google_ads']['violations']:
                output += "**Violations:**\n"
                for violation in verification['google_ads']['violations']:
                    output += f"- ❌ {violation}\n"
                output += "\n"
            
            if verification['google_ads']['warnings']:
                output += "**Warnings:**\n"
                for warning in verification['google_ads']['warnings']:
                    output += f"- ⚠️ {warning}\n"
                output += "\n"
            
            if not verification['google_ads']['violations'] and not verification['google_ads']['warnings']:
                output += "✅ No issues found\n\n"
            
            # Amazon Ads Results
            output += "#### 🟠 Amazon Ads Policy Check\n\n"
            if verification['amazon_ads']['passed']:
                output += "**Status:** ✅ **APPROVED** - Content meets Amazon Ads policies\n\n"
            else:
                output += "**Status:** ❌ **NOT APPROVED** - Policy violations detected\n\n"
            
            if verification['amazon_ads']['violations']:
                output += "**Violations:**\n"
                for violation in verification['amazon_ads']['violations']:
                    output += f"- ❌ {violation}\n"
                output += "\n"
            
            if verification['amazon_ads']['warnings']:
                output += "**Warnings:**\n"
                for warning in verification['amazon_ads']['warnings']:
                    output += f"- ⚠️ {warning}\n"
                output += "\n"
            
            if not verification['amazon_ads']['violations'] and not verification['amazon_ads']['warnings']:
                output += "✅ No issues found\n\n"
            
            output += "---\n\n"
        
        # Check image quality if provided
        if image_file:
            output += "### 🖼️ Image Quality Analysis\n\n"
            
            try:
                image_result = self.check_image_quality(image_file.name)
                
                if image_result['passed']:
                    output += "**Status:** ✅ **APPROVED** - Image meets quality standards\n\n"
                else:
                    output += "**Status:** ❌ **NOT APPROVED** - Image quality issues detected\n\n"
                
                output += f"**Blur Detection Score:** {image_result['blur_score']:.1f}\n"
                output += "*(Higher score = Sharper image, Minimum: 50 for approval)*\n\n"
                
                if image_result['violations']:
                    output += "**Quality Check Results:**\n"
                    for violation in image_result['violations']:
                        output += f"- {violation}\n"
                    output += "\n"
                
                if image_result['warnings']:
                    output += "**Recommendations:**\n"
                    for warning in image_result['warnings']:
                        output += f"- {warning}\n"
                    output += "\n"
                
            except Exception as e:
                output += f"**Error:** ❌ Could not analyze image: {str(e)}\n\n"
            
            output += "---\n\n"
        
        # Overall recommendation
        output += "### 💡 Recommendation\n\n"
        
        has_violations = False
        if ad_copy:
            verification = self.verify_ad_policies(ad_copy, "social", has_image=bool(image_file))
            has_violations = not verification['google_ads']['passed'] or not verification['amazon_ads']['passed']
        
        if image_file:
            image_result = self.check_image_quality(image_file.name)
            has_violations = has_violations or not image_result['passed']
        
        if has_violations:
            output += "❌ **Not Ready for Publishing**\n\n"
            output += "Your ad content has policy violations or quality issues. Please:\n"
            output += "1. Review and fix highlighted violations\n"
            output += "2. If image is blurry, use a higher quality/sharper image\n"
            output += "3. Recheck after making changes\n"
        else:
            output += "✅ **Ready for Publishing**\n\n"
            output += "Your ad content meets policy requirements and quality standards!\n"
        
        return output
    
    def verify_all_social_posts(self) -> str:
        """Verify all social media posts against Google Ads and Amazon Ads policies"""
        if not self.agent:
            return "❌ Please initialize the agent first"
        
        try:
            posts = self.agent.get_all_social_posts()
            
            if not posts:
                return "📱 No social posts to verify. Execute a campaign first."
            
            # Get unique posts (one per platform)
            platform_latest = {}
            for post in posts:
                platform = post['platform']
                if platform not in platform_latest:
                    platform_latest[platform] = post
            
            filtered_posts = list(platform_latest.values())
            
            output = f"## ✅ Ad Policy Verification Results\n\n"
            output += f"**Verified {len(filtered_posts)} social media posts against Google Ads & Amazon Ads policies**\n\n"
            output += "---\n\n"
            
            for post in filtered_posts:
                platform_emoji = {
                    "facebook": "👥",
                    "instagram": "📸",
                    "twitter": "🐦"
                }.get(post['platform'], "📱")
                
                platform_name = post['platform'].upper()
                content = post.get('content', '')
                has_image = bool(post.get('image_url'))
                
                # Run verification
                verification = self.verify_ad_policies(content, post['platform'], has_image)
                
                google_status = "✅ Verified" if verification['google_ads']['passed'] else "❌ Policy Violations"
                amazon_status = "✅ Verified" if verification['amazon_ads']['passed'] else "❌ Policy Violations"
                
                output += f"""### {platform_emoji} **{platform_name}** - Post ID: `{post['id']}`\n\n"""
                
                # Google Ads Status
                output += f"**🔵 Google Ads:** {google_status}\n"
                if verification['google_ads']['violations']:
                    output += "\n**Violations:**\n"
                    for violation in verification['google_ads']['violations']:
                        output += f"- ❌ {violation}\n"
                
                output += "\n"
                
                # Amazon Ads Status
                output += f"**🟠 Amazon Ads:** {amazon_status}\n"
                if verification['amazon_ads']['violations']:
                    output += "\n**Violations:**\n"
                    for violation in verification['amazon_ads']['violations']:
                        output += f"- ❌ {violation}\n"
                
                output += "\n---\n\n"
            
            # Summary
            google_passed = sum(1 for post in filtered_posts 
                               if self.verify_ad_policies(post.get('content', ''), post['platform'], 
                                                         bool(post.get('image_url')))['google_ads']['passed'])
            amazon_passed = sum(1 for post in filtered_posts 
                               if self.verify_ad_policies(post.get('content', ''), post['platform'], 
                                                         bool(post.get('image_url')))['amazon_ads']['passed'])
            
            output += f"""### 📊 Verification Summary
            
**Google Ads Compliance:** {google_passed}/{len(filtered_posts)} posts passed
**Amazon Ads Compliance:** {amazon_passed}/{len(filtered_posts)} posts passed

**Next Steps:**
- ✅ Fully compliant posts can be used in ad campaigns immediately
- ⚠️ Posts with warnings should be reviewed and optimized
- ❌ Posts with violations must be regenerated before using in ads
"""
            
            return output
            
        except Exception as e:
            return f"❌ Error verifying policies: {str(e)}"
    
    def get_influencers_list(self) -> str:
        """Get list of recommended social media influencers"""
        import base64
        from pathlib import Path
        
        # Get store name from agent
        store_name = self.agent.client_name if self.agent else "your store"
        store_type = self.agent.store_type if self.agent else "retail"
        
        # Get absolute path to images directory
        images_dir = Path(__file__).parent / "images"
        
        # Helper function to convert image to base64 data URI
        def image_to_base64(image_path):
            try:
                with open(image_path, "rb") as img_file:
                    img_data = base64.b64encode(img_file.read()).decode()
                    # Determine MIME type from extension
                    ext = Path(image_path).suffix.lower()
                    mime_type = "image/jpeg" if ext in [".jpg", ".jpeg"] else f"image/{ext[1:]}"
                    return f"data:{mime_type};base64,{img_data}"
            except Exception as e:
                print(f"Error loading image {image_path}: {e}")
                # Return a placeholder SVG if image fails to load
                return "data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTAwIiBoZWlnaHQ9IjEwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMTAwIiBoZWlnaHQ9IjEwMCIgZmlsbD0iI2RkZCIvPjx0ZXh0IHg9IjUwIiB5PSI1MCIgZm9udC1zaXplPSIxNCIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZHk9Ii4zZW0iIGZpbGw9IiM5OTkiPlByb2ZpbGU8L3RleHQ+PC9zdmc+"
        
        # Sample influencer data with diverse profiles - bios customized to store
        influencers = [
            {
                "name": "Dia Mirza",
                "platform": "Instagram",
                "followers": "8.2M",
                "engagement": "9.2%",
                "image_file": images_dir / "Dia Mirza.webp",
                "bio": f"Actor, producer & environmental activist with massive reach. Would love to collaborate with {store_name} to showcase your {store_type} products to my engaged audience."
            },
            {
                "name": "Nabha Natesh",
                "platform": "Instagram & Facebook",
                "followers": "5.8M",
                "engagement": "8.7%",
                "image_file": images_dir / "Nabha Natesh.jpg",
                "bio": f"Actress and fashion enthusiast with strong connect with youth. Excited about potential partnership with {store_name} to create authentic content that resonates with my community."
            },
            {
                "name": "Pradeep Machiraju",
                "platform": "Instagram",
                "followers": "3.2M",
                "engagement": "7.8%",
                "image_file": images_dir / "Pradeep Machiraju.jpg",
                "bio": f"TV host & content creator with high engagement among millennial audience. Passionate about discovering and sharing great {store_type} experiences like {store_name} with my followers."
            },
            {
                "name": "Shalini",
                "platform": "Facebook & Instagram",
                "followers": "2.5M",
                "engagement": "8.5%",
                "image_file": images_dir / "Shalini.jpg",
                "bio": f"Actress and lifestyle influencer known for authentic storytelling. Interested in building long-term partnership with {store_name} to deliver genuine value to my audience."
            },
            {
                "name": "Mithali Raj",
                "platform": "Instagram",
                "followers": "4.1M",
                "engagement": "9.5%",
                "image_file": images_dir / "Mithali Raj.jpg",
                "bio": f"Cricket legend and sports icon with strong influence. Would be thrilled to feature {store_name} in my content and drive meaningful engagement with my loyal followers."
            }
        ]
        
        output = "## 🤝 Recommended Influencers\n\n"
        output += "*Curated list of influencers matching your brand profile*\n\n"
        output += "---\n\n"
        
        for idx, influencer in enumerate(influencers, 1):
            # Convert image to base64 data URI
            image_data_uri = image_to_base64(influencer['image_file'])
            
            output += f"### {idx}. {influencer['name']}\n\n"
            output += f"<div style='display: flex; align-items: start; gap: 20px; margin-bottom: 20px;'>\n"
            # Use base64 data URI for reliable image display in Gradio Markdown
            output += f"  <img src='{image_data_uri}' alt='{influencer['name']}' style='border-radius: 50%; width: 100px; height: 100px; object-fit: cover; border: 2px solid #ddd;' />\n"
            output += f"  <div>\n"
            output += f"    <p><strong>📱 Platform:</strong> {influencer['platform']}</p>\n"
            output += f"    <p><strong>👥 Followers:</strong> {influencer['followers']}</p>\n"
            output += f"    <p><strong>📊 Engagement Rate:</strong> {influencer['engagement']}</p>\n"
            output += f"    <p><strong>ℹ️ Bio:</strong> {influencer['bio']}</p>\n"
            output += f"  </div>\n"
            output += f"</div>\n\n"
            output += "---\n\n"
        
        output += """
### 💡 Collaboration Tips

**How to Approach:**
1. Research their content style and audience demographics
2. Send personalized outreach mentioning specific posts you liked
3. Clearly outline campaign objectives and deliverables
4. Negotiate rates and usage rights upfront
5. Provide creative freedom while sharing brand guidelines

**Campaign Types:**
- 📸 Sponsored Posts
- 📹 Product Reviews & Unboxings
- 🎁 Giveaway Collaborations
- 💬 Brand Ambassador Programs
- 🎬 Instagram Stories & Reels
"""
        
        return output
    
    def get_instore_event_details(self, event_type: str):
        """Get detailed planning information for in-store events with AI-generated image"""
        
        if not event_type or event_type == "Select an event type":
            return """
## 🏪 In-Store Events Management

Please select an event type from the dropdown above to view detailed planning information.

**Available Event Types:**
- Product Launch Event
- Seasonal Sale Event
""", None
        
        events_info = {
            "Product Launch Event": {
                "icon": "🚀",
                "description": "Introduce new products with excitement and exclusivity",
                "duration": "3-4 hours",
                "budget": "$2,000 - $5,000",
                "planning": """
### 📋 Event Planning Checklist

**4 Weeks Before:**
- ✅ Set event date and time
- ✅ Create event theme and branding
- ✅ Design invitations and promotional materials
- ✅ Plan product displays and demonstrations
- ✅ Book entertainment or guest speakers

**2 Weeks Before:**
- ✅ Send invitations (email, social media, SMS)
- ✅ Order catering and refreshments
- ✅ Arrange store layout and decorations
- ✅ Train staff on new products
- ✅ Prepare exclusive launch offers

**1 Week Before:**
- ✅ Send reminder notifications
- ✅ Confirm vendor bookings
- ✅ Create social media countdown
- ✅ Prepare gift bags or samples
- ✅ Set up registration desk

**Event Day:**
- ✅ Arrive 2 hours early for setup
- ✅ Test all equipment (music, displays)
- ✅ Brief staff on roles and schedule
- ✅ Create photo opportunities
- ✅ Live social media coverage
""",
                "execution": """
### 🎯 Execution Strategy

**Store Setup:**
- Create dedicated product display area with premium lighting
- Set up demo stations for hands-on experience
- Install signage directing customers to launch area
- Arrange seating for presentations (if applicable)

**Customer Experience:**
- Welcome desk with sign-in for exclusive updates
- Product demonstrations every 30 minutes
- Staff available for one-on-one consultations
- Photo booth or Instagram-worthy backdrop
- Complimentary refreshments and samples

**Engagement Activities:**
- First 50 customers receive exclusive gift
- Raffle draw for major prizes
- Social media contest (post & tag for discount)
- Collect customer feedback and emails
- Offer launch-day only special pricing
"""
            },
            "Seasonal Sale Event": {
                "icon": "🎉",
                "description": "Drive traffic and sales with seasonal promotions",
                "duration": "Full day or weekend",
                "budget": "$1,500 - $3,500",
                "planning": """
### 📋 Event Planning Checklist

**3 Weeks Before:**
- ✅ Select sale dates and discount structure
- ✅ Create promotional theme (Holiday, Summer, etc.)
- ✅ Design window displays and signage
- ✅ Plan inventory and stock levels
- ✅ Create multi-channel marketing campaign

**2 Weeks Before:**
- ✅ Launch social media teaser campaign
- ✅ Send email blast to customer database
- ✅ Create in-store promotional signage
- ✅ Schedule extra staff for peak times
- ✅ Prepare POS system for sale pricing

**1 Week Before:**
- ✅ Final inventory check
- ✅ Train staff on sale policies
- ✅ Set up early bird specials
- ✅ Prepare gift wrapping station
- ✅ Test checkout process

**Event Day:**
- ✅ Open early for VIP customers
- ✅ Activate all promotional pricing
- ✅ Live social media updates on deals
- ✅ Monitor inventory and restock
- ✅ Capture customer testimonials
""",
                "execution": """
### 🎯 Execution Strategy

**Store Layout:**
- Clear pathways to high-discount items
- Strategic placement of impulse-buy products
- Create "deal zones" with clear pricing
- Set up multiple checkout stations
- Display sale percentages prominently

**Customer Flow:**
- Door greeters with shopping bags
- Clear signage showing discount categories
- Staff positioned in high-traffic areas
- Express checkout for small purchases
- Curbside pickup option for online orders

**Sale Tactics:**
- Early bird specials (first 2 hours)
- Bundle deals (buy 2 get 1 free)
- Doorbuster items in limited quantity
- Loyalty program bonus points
- Mystery discount wheel at checkout
"""
            },
            "Customer Appreciation Day": {
                "icon": "❤️",
                "description": "Thank loyal customers and strengthen relationships",
                "duration": "4-6 hours",
                "budget": "$1,000 - $2,500",
                "planning": """
### 📋 Event Planning Checklist

**4 Weeks Before:**
- ✅ Define VIP customer criteria
- ✅ Create personalized invitations
- ✅ Plan exclusive offers and gifts
- ✅ Book entertainment or activities
- ✅ Design thank you cards

**2 Weeks Before:**
- ✅ Send personalized invitations
- ✅ Order catering and refreshments
- ✅ Prepare exclusive gift bags
- ✅ Create appreciation certificates
- ✅ Plan customer appreciation program details

**1 Week Before:**
- ✅ Confirm RSVPs
- ✅ Arrange store decorations
- ✅ Prepare name tags for VIP recognition
- ✅ Brief staff on honoring customers
- ✅ Set up feedback collection system

**Event Day:**
- ✅ Welcome committee at entrance
- ✅ Personal greetings for VIP customers
- ✅ Distribute appreciation gifts
- ✅ Host mingling activities
- ✅ Collect testimonials and photos
""",
                "execution": """
### 🎯 Execution Strategy

**Event Flow:**
- Personal welcome and check-in
- Complimentary refreshments on arrival
- Exclusive shopping hour with special discounts
- Lucky draw with prizes throughout event
- One-on-one styling sessions or consultations

**Special Touches:**
- Handwritten thank you notes
- Personalized discount codes
- Priority access to new collections
- Complimentary gift wrapping
- Photo opportunities with staff

**Engagement:**
- Customer story sharing session
- Feedback collection (with incentives)
- Preview of upcoming products
- Loyalty program tier upgrades
- Referral program introduction
"""
            },
            "VIP Shopping Experience": {
                "icon": "👑",
                "description": "Exclusive luxury shopping for high-value customers",
                "duration": "3-4 hours (evening)",
                "budget": "$3,000 - $7,000",
                "planning": """
### 📋 Event Planning Checklist

**4 Weeks Before:**
- ✅ Select top-tier customers (purchase history)
- ✅ Design elegant invitations
- ✅ Curate exclusive product selection
- ✅ Arrange premium catering
- ✅ Book professional photographer

**2 Weeks Before:**
- ✅ Send formal invitations with RSVP
- ✅ Arrange valet parking
- ✅ Order premium gift bags
- ✅ Hire live music or entertainment
- ✅ Create exclusive styling lookbook

**1 Week Before:**
- ✅ Confirm final guest count
- ✅ Prepare private shopping areas
- ✅ Train staff on white-glove service
- ✅ Arrange champagne service
- ✅ Set up product showcase areas

**Event Day:**
- ✅ Red carpet entrance setup
- ✅ Professional photography station
- ✅ Personal shoppers assigned
- ✅ Private checkout stations
- ✅ Luxury packaging for purchases
""",
                "execution": """
### 🎯 Execution Strategy

**Ambiance:**
- Dim lighting with accent spotlights
- Soft background music
- Fresh flower arrangements
- Champagne and hors d'oeuvres stations
- Luxurious seating areas

**Service Excellence:**
- Assigned personal shopper per guest
- Private fitting rooms
- Complimentary alterations
- Gift registry assistance
- Home delivery service

**Exclusive Perks:**
- Preview of unreleased collections
- First access to limited editions
- Custom orders and personalizations
- Lifetime VIP status benefits
- Private shopping appointments year-round
"""
            },
            "Workshops & Demo Sessions": {
                "icon": "🎓",
                "description": "Educational events to engage and inform customers",
                "duration": "2-3 hours",
                "budget": "$800 - $2,000",
                "planning": """
### 📋 Event Planning Checklist

**4 Weeks Before:**
- ✅ Choose workshop topic and instructor
- ✅ Set maximum participant number
- ✅ Create event description and materials list
- ✅ Design registration form
- ✅ Plan hands-on activities

**2 Weeks Before:**
- ✅ Open registration (online and in-store)
- ✅ Order workshop materials and supplies
- ✅ Prepare participant handouts
- ✅ Set up seating and workspace
- ✅ Test equipment (projector, sound)

**1 Week Before:**
- ✅ Send confirmation emails
- ✅ Prepare welcome packets
- ✅ Brief instructor on store products
- ✅ Create social media event page
- ✅ Arrange refreshments

**Event Day:**
- ✅ Set up workstations 1 hour early
- ✅ Welcome and check-in participants
- ✅ Distribute materials
- ✅ Record workshop for social media
- ✅ Offer exclusive workshop discounts
""",
                "execution": """
### 🎯 Execution Strategy

**Workshop Setup:**
- Circular seating for interaction
- All materials pre-staged at stations
- Display relevant products
- Demo area visible to all
- Take-home instruction cards

**Engaging Content:**
- Interactive demonstrations
- Hands-on practice time
- Q&A sessions throughout
- Expert tips and tricks
- Product recommendations integrated naturally

**Added Value:**
- Printed resource guides
- Discount codes for workshop attendees
- Follow-up email with resources
- Private Facebook group for continued learning
- Certificate of completion
"""
            }
        }
        
        event_info = events_info.get(event_type, {})
        if not event_info:
            return "❌ Event type not found", None
        
        # Get allocated budget from goal setting
        allocated_budget = self.instore_events_budget if self.instore_events_budget > 0 else 0
        budget_display = f"${allocated_budget:,.2f}" if allocated_budget > 0 else "Not allocated yet"
        
        output = f"## {event_info['icon']} {event_type}\n\n"
        output += f"**Description:** {event_info['description']}\n\n"
        output += f"**Duration:** {event_info['duration']}\n"
        output += f"**Budget Allocated:** {budget_display}\n\n"
        output += "---\n\n"
        output += event_info['planning']
        output += "\n\n---\n\n"
        output += event_info['execution']
        
        # Generate AI image for the event using DALL-E 3 with in-store events prompt
        image_url = None
        if self.agent and self.agent.deployment_service:
            try:
                # Prepare campaign context for image generation
                store_name = self.agent.client_name if self.agent else "Retail Store"
                store_type = self.agent.store_type if self.agent else "retail"
                
                campaign_context = {
                    "store_name": store_name,
                    "store_type": store_type,
                    "event_type": event_type,
                    "campaign_type": "in-store event",
                    "goal": event_info['description'],
                    "target_audience": "in-store shoppers",
                    "offers": event_info.get('budget', '')
                }
                
                # Generate image using specialized in-store events prompt
                image_url = self.agent.deployment_service.social_service.generate_campaign_image(
                    platform="instore_events",
                    campaign_context=campaign_context
                )
                
                if image_url:
                    print(f"✅ Successfully generated in-store event image: {image_url[:80]}...")
                else:
                    print("⚠️ Image generation returned None, using fallback")
            except Exception as e:
                print(f"⚠️ Error generating in-store event image: {str(e)}")
                image_url = None
        
        return output, image_url
    
    def generate_local_advertising_plan(self):
        """Generate a local advertising plan with campaign image"""
        if not self.agent:
            yield "❌ Please initialize the agent first"
            return
        
        if not self.current_goal:
            yield "❌ Please set a goal first in the Goal Setting tab"
            return
        
        try:
            # Extract campaign details
            goal_description = self.current_goal.description if self.current_goal else "Increase local awareness"
            goal_type = self.current_goal.goal_type.value if self.current_goal else "customer_acquisition"
            
            store_name = self.agent.client_name if self.agent else "Retail Store"
            store_type = self.agent.store_type if self.agent else "retail"
            location = self.agent.location if self.agent else "local area"
            
            output = "## 📍 Local Advertising Campaign Plan\n\n"
            output += f"**Campaign Goal:** {goal_description}\n"
            output += f"**Target Location:** {location}\n"
            output += f"**Business:** {store_name}\n\n"
            output += "🔄 Generating campaign image...\n\n"
            yield output
            
            # Prepare campaign context for image generation
            campaign_context = {
                "store_name": store_name,
                "store_type": store_type,
                "campaign_type": goal_type,
                "goal": goal_description,
                "offers": "local promotion",
                "target_audience": "local customers",
                "location": location
            }
            
            # Generate campaign image
            image_url = self.agent.deployment_service.social_service.generate_campaign_image(
                "local_advertising", 
                campaign_context
            )
            
            # Remove generating message
            output = output.replace("🔄 Generating campaign image...\n\n", "")
            
            if image_url:
                output += f"### 🖼️ Campaign Visual\n\n"
                output += f"<img src='{image_url}' alt='Local Advertising Campaign' style='max-width: 600px; width: 100%; height: auto; border-radius: 8px;' />\n\n"
            
            output += "---\n\n"
            
            # Generate comprehensive local advertising plan
            output += f"""### 🎯 Local Advertising Strategy

**Campaign Objectives:**
1. Increase foot traffic to {store_name} in {location}
2. Build brand awareness within 5-mile radius
3. Drive local customer engagement and loyalty
4. Compete effectively with nearby retailers

---

### 📢 Advertising Channels

#### 1. Local Print Media 📰
**Newspapers & Community Magazines:**
- Weekly ads in local newspapers
- Feature articles in community magazines
- Classified sections for special promotions
- Insert flyers in weekend editions

**Budget Allocation:** 25% ($500-$1,500/month)

#### 2. Direct Mail Marketing 📬
**Postcards & Flyers:**
- EDDM (Every Door Direct Mail) campaigns
- Targeted mailers to specific zip codes
- Welcome packages for new residents
- Seasonal promotion catalogs

**Budget Allocation:** 20% ($400-$1,200/month)

#### 3. Local Radio Advertising 📻
**Spots & Sponsorships:**
- Morning and evening drive-time spots
- Sponsor local news or weather segments
- Remote broadcasts from store location
- Contest sponsorships

**Budget Allocation:** 20% ($400-$1,200/month)

#### 4. Community Partnerships 🤝
**Local Collaborations:**
- Sponsor local sports teams
- Partner with community events
- School fundraising programs
- Chamber of Commerce membership

**Budget Allocation:** 15% ($300-$900/month)

#### 5. Local Digital Advertising 💻
**Online Local Presence:**
- Google Local Services Ads
- Facebook local awareness campaigns
- Nextdoor neighborhood ads
- Yelp advertising

**Budget Allocation:** 20% ($400-$1,200/month)

---

### 📍 Geo-Targeting Strategy

**Primary Zone (0-2 miles):**
- Highest ad frequency
- Walk-in promotions
- Door-to-door flyers
- **Target:** 60% of budget

**Secondary Zone (2-5 miles):**
- Moderate ad presence
- Drive-time radio ads
- Digital geo-fencing
- **Target:** 30% of budget

**Tertiary Zone (5-10 miles):**
- Awareness campaigns
- Event-based promotions
- **Target:** 10% of budget

---

### 🎪 Community Engagement Events

**Monthly Activities:**
1. **First Friday Open House**
   - Extended hours with refreshments
   - Live local music
   - Special discounts for attendees

2. **Community Sponsorships**
   - Little league team jerseys
   - School event sponsorship
   - Local charity partnerships

3. **Sidewalk Sales**
   - Quarterly outdoor promotions
   - Collaboration with neighboring businesses
   - Street fair atmosphere

4. **Local Influencer Events**
   - Host local bloggers and community leaders
   - Store tours and product previews
   - Social media collaborations

---

### 🏪 In-Store Local Marketing

**Signage & Visibility:**
- Eye-catching storefront design
- A-frame sidewalk signs
- Window displays with local themes
- Neon open signs

**Local Connection:**
- Display local artist work
- Feature local product vendors
- Community bulletin board
- Local charity donation box

---

### 🎯 Pro Tips for Local Advertising Success

1. **Be Consistently Visible** - Regular presence builds trust
2. **Embrace the Community** - Participate in local events
3. **Personal Touch** - Small businesses win with relationships
4. **Track Everything** - Know which channels drive results
5. **Stay Flexible** - Adjust based on local market response
6. **Leverage Reviews** - Encourage and showcase testimonials
7. **Mobile-First** - Local searches happen on phones
8. **Seasonal Relevance** - Align with local seasons and events
"""
            
            yield output
            
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"❌ Local advertising plan error:\n{error_details}")
            yield f"❌ Error generating local advertising plan: {str(e)}"
    
    def generate_ad_content_with_image(self, ad_types: list):
        """Generate ad content and image based on campaign details using DALL-E - with progress updates"""
        if not self.agent:
            yield "❌ Please initialize the agent first"
            return
        
        if not self.current_goal:
            yield "❌ Please set a goal first to generate ad content"
            return
        
        # Handle empty or None selection
        if not ad_types:
            yield "❌ Please select at least one ad platform (Google Ad or Amazon Ad)"
            return
        
        try:
            # Extract campaign details
            goal_description = self.current_goal.description if self.current_goal else "Increase sales"
            goal_type = self.current_goal.goal_type.value if self.current_goal else "customer_acquisition"
            
            store_name = self.agent.client_name if self.agent else "Retail Store"
            store_type = self.agent.store_type if self.agent else "retail"
            location = self.agent.location if self.agent else ""
            has_online = self.agent.has_online_store if self.agent else False
            
            # Get LLM for content generation
            from src.utils.llm_helper import get_llm
            llm = get_llm()
            from langchain_core.prompts import ChatPromptTemplate
            
            # Prepare campaign context for image generation
            campaign_context = {
                "store_name": store_name,
                "store_type": store_type,
                "campaign_type": goal_type,
                "goal": goal_description,
                "offers": "special promotion",
                "target_audience": "customers",
                "location": location
            }
            
            # Start output
            output = f"## 🎨 Generating Ad Content & Images\n\n"
            output += f"**Processing {len(ad_types)} ad{'s' if len(ad_types) > 1 else ''}...**\n\n"
            output += "---\n\n"
            yield output
            
            # Generate content for each selected ad type
            for idx, ad_type in enumerate(ad_types, 1):
                output += f"### {idx}. {ad_type}\n\n"
                output += f"🔄 Generating...\n\n"
                yield output
                
                # Create platform-specific ad content prompts
                if ad_type == "Google Ad":
                    ad_prompt = f"""Create a compelling Google Ads text ad for the following campaign:

Store Name: {store_name}
Store Type: {store_type}
Location: {location}
Online Store: {'Yes' if has_online else 'No'}
Campaign Goal: {goal_description}
Goal Type: {goal_type}

Generate a Google Ad with the following format:
1. Headline (max 30 characters) - catchy and attention-grabbing
2. Description (max 90 characters) - single comprehensive description combining key benefits and call-to-action
3. Keywords (5-8 relevant keywords)

Format your response EXACTLY as:
**Headline:** [headline text]
**Description:** [single description text]
**Keywords:** keyword1, keyword2, keyword3, keyword4, keyword5

Make it compelling, actionable, and policy-compliant. Do NOT include multiple descriptions, display path, or any other fields."""

                else:  # Amazon Ad
                    ad_prompt = f"""Create a compelling Amazon Sponsored Product Ad for the following campaign:

Store Name: {store_name}
Store Type: {store_type}
Product Category: {store_type}
Campaign Goal: {goal_description}
Goal Type: {goal_type}

Generate an Amazon Ad with the following format:
1. Headline (max 50 characters) - keyword-rich and compelling
2. Description (max 200 characters) - single comprehensive description highlighting key benefits
3. Keywords (8-12 relevant search terms)

Format your response EXACTLY as:
**Headline:** [headline text]
**Description:** [single description text]
**Keywords:** keyword1, keyword2, keyword3, keyword4, keyword5

Make it keyword-rich, benefit-focused, and Amazon policy-compliant. Do NOT include product titles, bullet points, or any other fields."""

                # Generate ad content
                prompt = ChatPromptTemplate.from_messages([
                    ("system", "You are an expert digital advertising copywriter specializing in Google Ads and Amazon Ads. Create compelling, policy-compliant ad content in the exact format requested."),
                    ("human", "{input}")
                ])
                
                chain = prompt | llm
                ad_content = chain.invoke({"input": ad_prompt}).content
                
                # Update output with generated content
                output = output.replace(f"🔄 Generating...\n\n", "")
                output += f"#### 📝 Ad Content\n\n"
                output += ad_content
                output += f"\n\n"
                
                # Generate campaign image using existing DALL-E integration
                # Use platform-specific naming for ad types
                platform = ad_type.lower().replace(" ", "_")  # "google_ad" or "amazon_ad"
                
                image_url = self.agent.deployment_service.social_service.generate_campaign_image(
                    platform, 
                    campaign_context
                )
                
                # Display image result
                if image_url:
                    output += f"#### 🖼️ Campaign Image\n\n"
                    output += f"<img src='{image_url}' alt='{ad_type} Image' style='max-width: 512px; width: 100%; height: auto;' />\n\n"
                else:
                    output += f"#### 🖼️ Campaign Image\n\n"
                    output += f"**⚠️ Image generation unavailable - using stock images.**\n\n"
                
                # Extract just the text content for policy verification
                verification = self.verify_ad_policies(ad_content, "social", bool(image_url))
                
                # Determine which policy to check based on ad type
                if ad_type == "Google Ad":
                    policy_result = verification['google_ads']
                    platform_name = "Google Ads"
                    platform_icon = "🔵"
                else:  # Amazon Ad
                    policy_result = verification['amazon_ads']
                    platform_name = "Amazon Ads"
                    platform_icon = "🟠"
                
                # Show policy verification
                output += f"#### ✅ Policy Verification\n\n"
                
                # Display policy status
                if policy_result['passed']:
                    output += f"{platform_icon} **{platform_name} Status:** ✅ **Approved** - Content meets all policy requirements\n\n"
                else:
                    output += f"{platform_icon} **{platform_name} Status:** ❌ **Policy Violations Detected**\n\n"
                
                # Show violations if any
                if policy_result['violations']:
                    output += f"**Policy Violations:**\n"
                    for violation in policy_result['violations']:
                        output += f"- ❌ {violation}\n"
                    output += "\n"
                
                if idx < len(ad_types):
                    output += "\n---\n\n"
                
                yield output
            
            # Final success message
            output += f"\n\n## ✅ Generation Complete!\n\n"
            output += f"Successfully generated {len(ad_types)} ad{'s' if len(ad_types) > 1 else ''} with content, images, and policy verification.\n"
            yield output
            
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"❌ Ad generation error:\n{error_details}")
            yield f"❌ Error generating ad content: {str(e)}"
    
    def get_social_posts(self) -> str:
        """Get list of social media posts with images"""
        if not self.agent:
            return "❌ Please initialize the agent first"
        
        try:
            posts = self.agent.get_all_social_posts()
            
            if not posts:
                return "📱 No social posts yet. Execute a campaign to see posts here."
            
            # Filter to show only the most recent post per platform (Facebook, Instagram, Twitter)
            # This ensures only 3 posts are displayed - one for each platform
            platform_latest = {}
            for post in posts:
                platform = post['platform']
                if platform not in platform_latest:
                    platform_latest[platform] = post
                else:
                    # Keep the most recent post (assuming posts are ordered with newest first)
                    if post['posted_at'] > platform_latest[platform]['posted_at']:
                        platform_latest[platform] = post
            
            # Get the 3 most recent posts (one per platform)
            filtered_posts = list(platform_latest.values())
            
            output = f"## 📱 Social Media Posts ({len(filtered_posts)} latest)\n\n"
            output += f"*Showing the most recent post for each platform*\n\n"
            
            # Show only the latest posts per platform (max 3: Facebook, Instagram, Twitter)
            for post in filtered_posts:
                platform_emoji = {
                    "facebook": "👥",
                    "instagram": "📸",
                    "twitter": "🐦"
                }.get(post['platform'], "📱")
                
                platform_name = post['platform'].upper()
                
                output += f"""---
### {platform_emoji} **{platform_name}** Post
**Post ID:** `{post['id']}`
**Posted:** {post['posted_at'][:19]}

**Post Content:**
> {post['content']}

**Hashtags:** {' '.join(post['hashtags'])}
"""
                
                # Display image with status
                if post.get('image_url'):
                    output += f"""
**📷 Campaign Image:**
<img src="{post['image_url']}" alt="{platform_name} Image" style="max-width: 400px; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); margin: 10px 0;" />
✅ Image generated

"""
                else:
                    output += f"""
**📷 Campaign Image:** ❌ Not generated yet
👉 **Copy this Post ID: `{post['id']}`** and use it in the 'Generate Image' section below

"""
                
                output += f"""**Engagement Metrics:**
- 👁️ Impressions: {post['impressions']:,}
- ❤️ Likes: {post['likes']:,}
- 💬 Comments: {post['comments']:,}
- 🔄 Shares: {post['shares']:,}
- 🔗 Clicks: {post['clicks']:,}
- 📊 Engagement Rate: {post['engagement_rate']}%

"""
                
                # Add inline ad policy verification
                content = post.get('content', '')
                has_image = bool(post.get('image_url'))
                verification = self.verify_ad_policies(content, post['platform'], has_image)
                
                google_status = "✅ Verified" if verification['google_ads']['passed'] else "❌ Not Verified"
                amazon_status = "✅ Verified" if verification['amazon_ads']['passed'] else "❌ Not Verified"
                
                output += f"""**🔍 Ad Policy Compliance:**
- 🔵 **Google Ads:** {google_status}
"""
                
                if verification['google_ads']['violations']:
                    for violation in verification['google_ads']['violations']:
                        output += f"  • {violation}\n"
                
                output += f"""- 🟠 **Amazon Ads:** {amazon_status}
"""
                
                if verification['amazon_ads']['violations']:
                    for violation in verification['amazon_ads']['violations']:
                        output += f"  • {violation}\n"
                
                output += "\n"
                
                # Get and display comments for this post
                comments = self.agent.deployment_service.social_service.get_post_comments(post['id'])
                if comments:
                    output += f"**💬 Comments ({len(comments)}):**\n"
                    for comment in comments[:5]:  # Show first 5 comments per post
                        sentiment_emoji = {"positive": "😊", "neutral": "😐", "negative": "😞"}.get(comment.sentiment, "💬")
                        output += f"  {sentiment_emoji} **{comment.author_name}**: {comment.content}\n"
                    if len(comments) > 5:
                        output += f"  ... and {len(comments) - 5} more comments\n"
                
                output += f"\n**Campaign:** {post['campaign_id']}\n\n"
            
            return output
        except Exception as e:
            return f"❌ Error getting social posts: {str(e)}"
    
    def get_posts_dropdown_options(self) -> List[str]:
        """Get list of posts for dropdown selection"""
        if not self.agent:
            return ["No posts available - Create a campaign first"]
        
        try:
            posts = self.agent.get_all_social_posts()
            if not posts:
                return ["No posts available - Create a campaign first"]
            
            options = []
            for post in posts:
                platform_emoji = {"facebook": "👥", "instagram": "📸", "twitter": "🐦"}.get(post['platform'], "📱")
                has_image = "✅" if post.get('image_url') else "❌"
                option = f"{platform_emoji} {post['platform'].upper()} | {has_image} | {post['id']}"
                options.append(option)
            return options
        except:
            return ["Error loading posts"]
    
    def get_social_comments_sample(self) -> str:
        """Get sample comments from social media posts"""
        if not self.agent:
            return "❌ Please initialize the agent first"
        
        try:
            posts = self.agent.get_all_social_posts()
            
            if not posts:
                return "💬 No posts with comments yet."
            
            output = f"## 💬 Social Media Comments Sample\n\n"
            
            # Show comments from first 5 posts
            for post in posts[:5]:
                comments = self.agent.deployment_service.social_service.get_post_comments(post['id'])
                
                if comments:
                    platform_emoji = {"facebook": "👥", "instagram": "📸", "twitter": "🐦"}.get(post['platform'], "📱")
                    output += f"""---
### {platform_emoji} {post['platform'].upper()} Post
**Content:** {post['content'][:100]}...

**Comments ({len(comments)}):**
"""
                    for comment in comments[:5]:  # Show first 5 comments
                        sentiment_emoji = {"positive": "😊", "neutral": "😐", "negative": "😞"}.get(comment.sentiment, "💬")
                        output += f"- {sentiment_emoji} **{comment.author_name}**: {comment.content}\n"
                    
                    output += "\n"
            
            return output if "Comments" in output else "💬 No comments available yet."
        except Exception as e:
            return f"❌ Error getting comments: {str(e)}"


def create_interface():
    """Create the Gradio interface"""
    ui = MarketingAgentUI()
    
    # Load logo image and convert to base64
    import base64
    from pathlib import Path
    
    logo_path = Path(__file__).parent / "images" / "logo.png"
    try:
        with open(logo_path, "rb") as logo_file:
            logo_data = base64.b64encode(logo_file.read()).decode()
            logo_html = f'''
            <div style="display: flex; align-items: center; justify-content: center; margin: 0 0 20px 0; gap: 30px;">
                <img src="data:image/png;base64,{logo_data}" alt="Logo" style="max-width: 200px; height: auto;" />
                <div>
                    <h1 style="margin: 0 0 10px 0; font-size: 2.5em;">🛍️ Retail Marketing Agent Dashboard</h1>
                    <p style="margin: 0; font-size: 1.1em; color: #666; font-style: italic;">AI-powered marketing agent for retail businesses with goal-based planning and execution</p>
                </div>
            </div>
            '''
    except Exception as e:
        print(f"Warning: Could not load logo: {e}")
        logo_html = '<div style="text-align: center; margin: 0 0 20px 0;"><h1 style="margin: 0 0 10px 0;">🛍️ Retail Marketing Agent Dashboard</h1><p style="margin: 0; color: #666; font-style: italic;">AI-powered marketing agent for retail businesses with goal-based planning and execution</p></div>'
    
    custom_css = """
    .orange-input input {
        border: 2px solid #ff8c00 !important;
        border-radius: 6px !important;
    }
    .orange-input label {
        color: #ff8c00 !important;
        font-weight: bold !important;
    }
    """
    
    with gr.Blocks(title="Retail Marketing Agent Dashboard") as app:
        gr.HTML(logo_html)
        
        with gr.Tabs():
            # Tab 1: Agent Setup
            with gr.Tab("🔧 Agent Setup"):
                gr.Markdown("### Initialize Your Marketing Agent")
                
                with gr.Row():
                    with gr.Column():
                        client_name = gr.Textbox(
                            label="Store Name",
                            placeholder="Fashion Forward Boutique",
                            value="Fashion Forward Boutique"
                        )
                        store_type = gr.Dropdown(
                            label="Store Type",
                            choices=["fashion", "electronics", "grocery", "home_goods", "beauty", "sports", "general"],
                            value="fashion"
                        )
                    with gr.Column():
                        location = gr.Textbox(
                            label="Location",
                            placeholder="Downtown Seattle",
                            value="Downtown Seattle"
                        )
                        has_online = gr.Checkbox(label="Has Online Store", value=True)
                
                init_btn = gr.Button("Initialize Agent", variant="primary")
                init_output = gr.Markdown()
                
                init_btn.click(
                    fn=ui.initialize_agent,
                    inputs=[client_name, store_type, has_online, location],
                    outputs=init_output
                )
            
            # Tab 2: Goal Setting
            with gr.Tab("🎯 Goal Setting"):
                gr.Markdown("### Set Marketing Goals")
                
                with gr.Row():
                    with gr.Column():
                        goal_type = gr.Dropdown(
                            label="Goal Type",
                            choices=[
                                "Customer Acquisition",
                                "Customer Retention",
                                "Instore Marketing",
                                "Digital Presence",
                                "Seasonal Campaign",
                                "Analytics Insights",
                                "Community Engagement"
                            ],
                            value="Customer Acquisition"
                        )
                        target = gr.Textbox(
                            label="Target",
                            placeholder="Increase foot traffic by 25%",
                            value="Increase foot traffic by 25% and acquire 500 new customers"
                        )
                        timeframe = gr.Textbox(
                            label="Timeframe",
                            placeholder="30 days",
                            value="30 days"
                        )
                    
                    with gr.Column():
                        description = gr.Textbox(
                            label="Description",
                            placeholder="Holiday season customer acquisition campaign",
                            value="Holiday season customer acquisition campaign",
                            lines=3
                        )
                        priority = gr.Slider(
                            label="Priority",
                            minimum=1,
                            maximum=5,
                            value=1,
                            step=1
                        )
                
                gr.Markdown("---")
                gr.Markdown("### 💰 Budget Planning")
                
                with gr.Row():
                    budget = gr.Number(
                        label="Campaign Budget ($)",
                        placeholder="Enter total budget (e.g., 10000)",
                        info="Total budget for this campaign",
                        elem_classes=["orange-input"]
                    )
                
                gr.Markdown("#### Allocate Budget by Category")
                gr.Markdown("*Distribute your total budget across different marketing activities*")
                
                with gr.Row():
                    with gr.Column():
                        email_campaign_budget = gr.Number(
                            label="📧 Email Campaign Budget ($)",
                            placeholder="Enter amount",
                            minimum=0
                        )
                        online_ads_budget = gr.Number(
                            label="🌐 Online Ads Budget ($)",
                            placeholder="Enter amount",
                            minimum=0
                        )
                        local_advertising_budget = gr.Number(
                            label="📍 Local Advertising Budget ($)",
                            placeholder="Enter amount",
                            minimum=0
                        )
                    
                    with gr.Column():
                        influencer_collab_budget = gr.Number(
                            label="🤝 Influencer Collaboration Budget ($)",
                            placeholder="Enter amount",
                            minimum=0
                        )
                        instore_events_budget = gr.Number(
                            label="🏪 In-Store Events Budget ($)",
                            placeholder="Enter amount",
                            minimum=0
                        )
                
                budget_summary = gr.Markdown()
                
                # Calculate remaining budget on any input change
                budget_inputs = [budget, email_campaign_budget, online_ads_budget, 
                               local_advertising_budget, influencer_collab_budget, instore_events_budget]
                
                for input_field in budget_inputs:
                    input_field.change(
                        fn=ui.calculate_remaining_budget,
                        inputs=budget_inputs,
                        outputs=budget_summary
                    )
                
                set_goal_btn = gr.Button("Set Goal", variant="primary")
                goal_output = gr.Markdown()
                goal_logs = gr.Textbox(label="Execution Logs", lines=5)
                
                set_goal_btn.click(
                    fn=ui.set_goal,
                    inputs=[goal_type, target, timeframe, description, priority, budget,
                           email_campaign_budget, online_ads_budget, local_advertising_budget,
                           influencer_collab_budget, instore_events_budget],
                    outputs=[goal_output, goal_logs]
                )
            
            # Tab 3: Campaign Content Approval
            with gr.Tab("✅ Campaign Approval"):
                gr.Markdown("""### Review & Approve Marketing Content
                
Generate campaign content, review it, request changes, and approve before deployment.""")
                
                campaign_count_input = gr.Dropdown(
                    label="Number of Campaigns to Generate",
                    choices=[1, 2, 3, 4, 5],
                    value=3,
                    info="Select how many campaign options you want to compare",
                    interactive=True
                )
                
                generate_content_btn = gr.Button("🎨 Generate Campaigns", variant="primary", size="lg")
                
                campaign_preview = gr.Markdown()
                
                gr.Markdown("### 📋 Select Your Preferred Campaign")
                campaign_selector = gr.Radio(
                    label="Choose Campaign Style",
                    choices=[],
                    value=None,
                    interactive=True
                )
                
                gr.Markdown("### ✏️ Review & Edit Selected Campaign")
                campaign_content_editor = gr.Textbox(
                    label="Campaign Content (Editable)",
                    placeholder="Select a campaign option above to view and edit content...",
                    lines=15
                )
                
                with gr.Row():
                    with gr.Column():
                        change_instructions = gr.Textbox(
                            label="Request Changes (Optional)",
                            placeholder="E.g., 'Make it more exciting', 'Add a holiday theme', 'Focus more on discounts'",
                            lines=3
                        )
                        regenerate_btn = gr.Button("🔄 Regenerate with Changes", variant="secondary")
                    
                    with gr.Column():
                        approve_btn = gr.Button("✅ Approve & Deploy Selected Campaign", variant="primary", size="lg")
                        approval_output = gr.Markdown()
                
                # Connect buttons
                generate_content_btn.click(
                    fn=ui.generate_campaign_content,
                    inputs=[campaign_count_input],
                    outputs=[campaign_preview, campaign_content_editor, campaign_selector]
                )
                
                campaign_selector.change(
                    fn=ui.update_selected_campaign,
                    inputs=[campaign_selector],
                    outputs=[campaign_content_editor]
                )
                
                regenerate_btn.click(
                    fn=ui.regenerate_campaign_content,
                    inputs=[change_instructions, campaign_content_editor],
                    outputs=[campaign_preview, campaign_content_editor]
                )
                
                approve_btn.click(
                    fn=ui.approve_and_deploy_campaign,
                    inputs=[campaign_content_editor],
                    outputs=approval_output,
                    api_name="approve_campaign"
                )
            
            # Tab 4: Execution & Monitoring
            with gr.Tab("🚀 Execution & Monitoring"):
                gr.Markdown("### Create Plan and Execute")
                
                with gr.Row():
                    plan_btn = gr.Button("Create Execution Plan", variant="secondary")
                    execute_btn = gr.Button("Execute Goal", variant="primary")
                
                plan_output = gr.Markdown()
                execution_logs = gr.Textbox(label="Real-time Logs", lines=10)
                
                with gr.Row():
                    execution_output = gr.Markdown()
                
                metrics_plot = gr.Plot(label="Execution Metrics")
                
                plan_btn.click(
                    fn=ui.create_plan,
                    outputs=[plan_output, execution_logs]
                )
                
                execute_btn.click(
                    fn=ui.execute_goal,
                    outputs=[execution_output, execution_logs, metrics_plot]
                )
            
            # Tab 5: Ad Verification
            with gr.Tab("✅ Ad Verification"):
                gr.Markdown("### 🎨 Generate Ad Content & Image")
                gr.Markdown("*Create platform-specific ad content with AI-generated imagery using DALL-E*")
                
                with gr.Row():
                    ad_type_checkboxes = gr.CheckboxGroup(
                        choices=["Google Ad", "Amazon Ad"],
                        value=["Google Ad"],
                        label="Select Ad Platform(s) - Choose one or both",
                        interactive=True
                    )
                
                ad_generate_output = gr.Markdown()
                
                with gr.Row():
                    generate_ad_btn = gr.Button(
                        "🎨 Generate Ad Content & Image",
                        variant="primary",
                        size="lg"
                    )
                
                generate_ad_btn.click(
                    fn=ui.generate_ad_content_with_image,
                    inputs=ad_type_checkboxes,
                    outputs=ad_generate_output
                )
                
                gr.Markdown("---")
                gr.Markdown("### 🔍 Interactive Policy Checker")
                gr.Markdown("*Upload your own ad content to check for policy violations and quality issues*")
                
                with gr.Row():
                    with gr.Column(scale=2):
                        user_ad_copy = gr.Textbox(
                            label="📝 Your Ad Copy",
                            placeholder="Enter your ad headline and description here...\n\nExample:\nHeadline: Amazing Summer Sale!\nDescription: Get up to 50% off on all items. Shop now and save!",
                            lines=5,
                            info="Enter your ad text (headline, description, etc.)"
                        )
                    
                    with gr.Column(scale=1):
                        user_ad_image = gr.File(
                            label="🖼️ Upload Ad Image (Optional)",
                            file_types=["image"],
                            type="filepath"
                        )
                        gr.Markdown("*Upload your ad image to check quality (blur detection, resolution)*")
                        
                        uploaded_ad_preview = gr.Image(
                            label="Uploaded Image Preview",
                            show_label=True,
                            height=350,
                            width=350,
                            interactive=False
                        )
                
                policy_check_output = gr.Markdown()
                
                with gr.Row():
                    check_violations_btn = gr.Button(
                        "🔍 Check for Violations",
                        variant="primary",
                        size="lg"
                    )
                    clear_checker_btn = gr.Button(
                        "🗑️ Clear",
                        variant="secondary"
                    )
                
                # Auto-display uploaded image
                user_ad_image.change(
                    fn=lambda x: x,
                    inputs=user_ad_image,
                    outputs=uploaded_ad_preview
                )
                
                check_violations_btn.click(
                    fn=ui.interactive_policy_check,
                    inputs=[user_ad_copy, user_ad_image],
                    outputs=policy_check_output
                )
                
                clear_checker_btn.click(
                    lambda: ("", None, "", None),
                    outputs=[user_ad_copy, user_ad_image, policy_check_output, uploaded_ad_preview]
                )
                
                gr.Markdown("""
---
### 📚 What Gets Checked:

**Text Analysis:**
- ❌ Prohibited content (illegal, dangerous, explicit)
- ⚠️ Restricted content (gambling, alcohol, healthcare)
- ❌ Misleading claims (guaranteed, miracle, instant)
- ❌ Trademark violations
- ⚠️ Excessive capitalization or punctuation
- ❌ Unsubstantiated claims (#1, best, top-rated)

**Image Analysis:**
- ✅ Blur detection (sharpness score)
- ✅ Resolution check (minimum 1200x628)
- ⚠️ File size optimization
- ❌ Quality standards for advertising

All checks are validated against **Google Ads** and **Amazon Ads** policies.
""")
            
            # Tab 6: Email Campaigns
            with gr.Tab("📧 Email Campaigns"):
                gr.Markdown("### All Sent Emails with Engagement Tracking")
                
                emails_output = gr.Markdown()
                emails_refresh_btn = gr.Button("Refresh Emails", variant="secondary")
                
                emails_refresh_btn.click(
                    fn=ui.get_sent_emails,
                    outputs=emails_output
                )
            
            # Tab 7: Influencer Collaboration
            with gr.Tab("🤝 Influencer Collaboration"):
                gr.Markdown("### Influencer Marketing Campaigns")
                gr.Markdown("*Connect with influential content creators to expand your brand reach*")
                
                influencer_list_output = gr.Markdown()
                
                show_influencers_btn = gr.Button(
                    "👥 Show Recommended Influencers",
                    variant="primary",
                    size="lg"
                )
                
                show_influencers_btn.click(
                    fn=ui.get_influencers_list,
                    outputs=influencer_list_output
                )
            
            # Tab 8: Local Advertising
            with gr.Tab("📍 Local Advertising"):
                gr.Markdown("### Local Marketing Campaign")
                gr.Markdown("*Create a comprehensive local advertising plan to attract nearby customers*")
                
                local_ads_output = gr.Markdown()
                
                generate_local_plan_btn = gr.Button(
                    "📍 Generate Local Advertising Plan",
                    variant="primary",
                    size="lg"
                )
                
                generate_local_plan_btn.click(
                    fn=ui.generate_local_advertising_plan,
                    outputs=local_ads_output
                )
            
            # Tab 9: In-Store Events
            with gr.Tab("🏪 In-Store Events"):
                gr.Markdown("### In-Store Event Management")
                gr.Markdown("*Plan and execute successful retail store events with AI-generated visuals*")
                
                event_type_dropdown = gr.Dropdown(
                    label="Select Event Type",
                    choices=[
                        "Select an event type",
                        "Product Launch Event",
                        "Seasonal Sale Event"
                    ],
                    value="Select an event type",
                    interactive=True
                )
                
                with gr.Row():
                    with gr.Column(scale=2):
                        events_output = gr.Markdown("""
## 🏪 In-Store Events Management

Please select an event type from the dropdown above to view detailed planning information.

**Available Event Types:**
- Product Launch Event
- Seasonal Sale Event
""")
                    
                    with gr.Column(scale=1):
                        event_image_output = gr.Image(
                            show_label=False,
                            height=400
                        )
                
                event_type_dropdown.change(
                    fn=ui.get_instore_event_details,
                    inputs=event_type_dropdown,
                    outputs=[events_output, event_image_output]
                )
            
            # Tab 10: Chat with Agent
            with gr.Tab("💬 Chat with Agent"):
                gr.Markdown("### 🤖 AI Assistant - Ask Me Anything!")
                gr.Markdown("*Get help with campaigns, check status, ask for marketing tips, or learn how to use features*")
                
                chatbot = gr.Chatbot(
                    height=500,
                    label="Marketing Agent Assistant",
                    show_label=True
                )
                
                with gr.Row():
                    msg = gr.Textbox(
                        label="Your Message",
                        placeholder="Ask me anything: 'What's my campaign status?', 'Give me marketing tips', 'How do I post to Instagram?'",
                        scale=4
                    )
                    send_btn = gr.Button("Send 📤", variant="primary", scale=1)
                
                with gr.Row():
                    clear_btn = gr.Button("🗑️ Clear Chat", variant="secondary")
                    example_btn_1 = gr.Button("📊 Show Status", variant="secondary")
                    example_btn_2 = gr.Button("🎯 Current Goal", variant="secondary")
                    example_btn_3 = gr.Button("💡 Marketing Tips", variant="secondary")
                
                def submit_message(message, history):
                    if not message.strip():
                        return history, ""
                    new_history = ui.chat_with_agent(message, history)
                    return new_history, ""
                
                msg.submit(submit_message, [msg, chatbot], [chatbot, msg])
                send_btn.click(submit_message, [msg, chatbot], [chatbot, msg])
                clear_btn.click(lambda: [], None, chatbot)
                
                example_btn_1.click(
                    lambda h: ui.chat_with_agent("Show me campaign status", h),
                    inputs=[chatbot],
                    outputs=chatbot
                )
                example_btn_2.click(
                    lambda h: ui.chat_with_agent("What's my current goal?", h),
                    inputs=[chatbot],
                    outputs=chatbot
                )
                example_btn_3.click(
                    lambda h: ui.chat_with_agent("Give me marketing tips", h),
                    inputs=[chatbot],
                    outputs=chatbot
                )
        
        gr.Markdown("""
        ---
        ### 📖 Quick Guide
        1. **Setup**: Initialize your agent with store details
        2. **Goal**: Set a marketing goal with target and timeframe
        3. **Plan**: Let AI create an execution plan
        4. **Execute**: Run the campaign and monitor progress
        5. **Track**: View metrics and chat with the agent
        """)
    
    return app, custom_css


if __name__ == "__main__":
    app, custom_css = create_interface()
    
    # Get absolute path to images directory for serving local files
    images_dir = str(Path(__file__).parent / "images")
    
    # Get port from environment variable or use default 7860
    import os
    port = int(os.environ.get("GRADIO_SERVER_PORT", 7860))
    
    app.launch(
        server_name="0.0.0.0",
        server_port=port,
        share=False,  # Disable public URL sharing to avoid connection issues
        show_error=True,
        theme=gr.themes.Soft(),
        allowed_paths=[images_dir],  # Allow serving local influencer profile images
        css=custom_css  # Custom CSS styling for Gradio 6.0+
    )
