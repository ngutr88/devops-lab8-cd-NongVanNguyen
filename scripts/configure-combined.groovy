import jenkins.model.Jenkins
import hudson.plugins.git.*
import org.jenkinsci.plugins.workflow.cps.CpsScmFlowDefinition
import org.jenkinsci.plugins.workflow.job.WorkflowJob
def j = Jenkins.get()
def job = j.getItem('DevOps-Lab8-CI-CD-Pipeline')
if (job == null) job = j.createProject(WorkflowJob, 'DevOps-Lab8-CI-CD-Pipeline')
def scm = new GitSCM([new UserRemoteConfig('https://github.com/ngutr88/devops-lab8-cd-NongVanNguyen.git', null, null, 'github-credentials')],
    [new BranchSpec('*/main')], false, [], null, null, [])
job.setDefinition(new CpsScmFlowDefinition(scm, 'Jenkinsfile.ci-cd'))
job.save()
println('Combined CI/CD job configured')
