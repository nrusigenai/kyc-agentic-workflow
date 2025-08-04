import { useState } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Checkbox } from '@/components/ui/checkbox'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Upload, FileText, Shield, Search, Calculator, CheckCircle, AlertTriangle, XCircle } from 'lucide-react'

interface CustomerData {
  full_name: string
  date_of_birth: string
  nationality: string
  citizenship: string
  address: string
  phone: string
  email: string
  occupation: string
  employer: string
  net_worth: number | null
  source_of_wealth: string
  is_pep: boolean
}

interface KYCResponse {
  case_id: string
  status: string
  customer_data: CustomerData
  analysis_results: {
    agent_response: string
    internal_database_check: string
    document_analysis: string
    external_searches: string
    wealth_assessment: string
  }
  risk_assessment: {
    risk_score: number
    risk_level: string
    risk_factors: string[]
    recommendation: string
  }
  recommendations: string[]
  timestamp: string
  documents_processed: number
}

function App() {
  const [customerData, setCustomerData] = useState<CustomerData>({
    full_name: '',
    date_of_birth: '',
    nationality: '',
    citizenship: '',
    address: '',
    phone: '',
    email: '',
    occupation: '',
    employer: '',
    net_worth: null,
    source_of_wealth: '',
    is_pep: false
  })

  const [files, setFiles] = useState<FileList | null>(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<KYCResponse | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [activeTab, setActiveTab] = useState('form')

  const handleInputChange = (field: keyof CustomerData, value: any) => {
    setCustomerData(prev => ({
      ...prev,
      [field]: value
    }))
  }

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFiles(e.target.files)
  }

  const processKYC = async () => {
    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const apiUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000'
      
      const response = await fetch(`${apiUrl}/kyc/process`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          customer_data: customerData,
          document_types: files ? Array.from(files).map(f => f.name) : [],
          priority: 'standard'
        })
      })

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }

      const data: KYCResponse = await response.json()
      console.log('Setting result data:', data)
      setResult(data)
      setActiveTab('results')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
    } finally {
      setLoading(false)
    }
  }

  const getRiskBadgeColor = (level: string) => {
    switch (level) {
      case 'LOW': return 'bg-green-100 text-green-800'
      case 'MEDIUM': return 'bg-yellow-100 text-yellow-800'
      case 'HIGH': return 'bg-red-100 text-red-800'
      default: return 'bg-gray-100 text-gray-800'
    }
  }

  const getRiskIcon = (level: string) => {
    switch (level) {
      case 'LOW': return <CheckCircle className="h-4 w-4" />
      case 'MEDIUM': return <AlertTriangle className="h-4 w-4" />
      case 'HIGH': return <XCircle className="h-4 w-4" />
      default: return <Shield className="h-4 w-4" />
    }
  }

  return (
    <div className="min-h-screen bg-gray-50 p-4">
      <div className="max-w-6xl mx-auto">
        <div className="mb-8 text-center">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">KYC Agentic Workflow</h1>
          <p className="text-lg text-gray-600">AI-powered Know Your Customer processing using Google's Agent Development Kit</p>
        </div>

        <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-6">
          <TabsList className="grid w-full grid-cols-2">
            <TabsTrigger value="form">KYC Processing</TabsTrigger>
            <TabsTrigger value="results" disabled={!result}>Results & Analysis</TabsTrigger>
          </TabsList>

          <TabsContent value="form" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <FileText className="h-5 w-5" />
                  Customer Information
                </CardTitle>
                <CardDescription>
                  Enter customer details for KYC processing and risk assessment
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <Label htmlFor="full_name">Full Name *</Label>
                    <Input
                      id="full_name"
                      value={customerData.full_name}
                      onChange={(e) => handleInputChange('full_name', e.target.value)}
                      placeholder="Enter full legal name"
                    />
                  </div>
                  <div>
                    <Label htmlFor="date_of_birth">Date of Birth</Label>
                    <Input
                      id="date_of_birth"
                      type="date"
                      value={customerData.date_of_birth}
                      onChange={(e) => handleInputChange('date_of_birth', e.target.value)}
                    />
                  </div>
                  <div>
                    <Label htmlFor="nationality">Nationality</Label>
                    <Input
                      id="nationality"
                      value={customerData.nationality}
                      onChange={(e) => handleInputChange('nationality', e.target.value)}
                      placeholder="e.g., American, British"
                    />
                  </div>
                  <div>
                    <Label htmlFor="citizenship">Citizenship</Label>
                    <Input
                      id="citizenship"
                      value={customerData.citizenship}
                      onChange={(e) => handleInputChange('citizenship', e.target.value)}
                      placeholder="Country of citizenship"
                    />
                  </div>
                  <div>
                    <Label htmlFor="phone">Phone Number</Label>
                    <Input
                      id="phone"
                      value={customerData.phone}
                      onChange={(e) => handleInputChange('phone', e.target.value)}
                      placeholder="+1 (555) 123-4567"
                    />
                  </div>
                  <div>
                    <Label htmlFor="email">Email Address</Label>
                    <Input
                      id="email"
                      type="email"
                      value={customerData.email}
                      onChange={(e) => handleInputChange('email', e.target.value)}
                      placeholder="customer@example.com"
                    />
                  </div>
                  <div>
                    <Label htmlFor="occupation">Occupation</Label>
                    <Input
                      id="occupation"
                      value={customerData.occupation}
                      onChange={(e) => handleInputChange('occupation', e.target.value)}
                      placeholder="Job title or profession"
                    />
                  </div>
                  <div>
                    <Label htmlFor="employer">Employer</Label>
                    <Input
                      id="employer"
                      value={customerData.employer}
                      onChange={(e) => handleInputChange('employer', e.target.value)}
                      placeholder="Company name"
                    />
                  </div>
                  <div>
                    <Label htmlFor="net_worth">Net Worth (USD)</Label>
                    <Input
                      id="net_worth"
                      type="number"
                      value={customerData.net_worth || ''}
                      onChange={(e) => handleInputChange('net_worth', e.target.value ? parseFloat(e.target.value) : null)}
                      placeholder="1000000"
                    />
                  </div>
                  <div>
                    <Label htmlFor="source_of_wealth">Source of Wealth</Label>
                    <Select onValueChange={(value) => handleInputChange('source_of_wealth', value)}>
                      <SelectTrigger>
                        <SelectValue placeholder="Select source" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="employment">Employment</SelectItem>
                        <SelectItem value="business">Business Ownership</SelectItem>
                        <SelectItem value="investment">Investment Returns</SelectItem>
                        <SelectItem value="inheritance">Inheritance</SelectItem>
                        <SelectItem value="real_estate">Real Estate</SelectItem>
                        <SelectItem value="other">Other</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>

                <div>
                  <Label htmlFor="address">Address</Label>
                  <Textarea
                    id="address"
                    value={customerData.address}
                    onChange={(e) => handleInputChange('address', e.target.value)}
                    placeholder="Full residential address"
                    rows={3}
                  />
                </div>

                <div className="flex items-center space-x-2">
                  <Checkbox
                    id="is_pep"
                    checked={customerData.is_pep}
                    onCheckedChange={(checked) => handleInputChange('is_pep', checked)}
                  />
                  <Label htmlFor="is_pep">Politically Exposed Person (PEP)</Label>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Upload className="h-5 w-5" />
                  Document Upload
                </CardTitle>
                <CardDescription>
                  Upload customer documents for analysis (optional)
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center">
                  <Upload className="h-12 w-12 mx-auto text-gray-400 mb-4" />
                  <Label htmlFor="documents" className="cursor-pointer">
                    <span className="text-sm text-gray-600">
                      Click to upload documents or drag and drop
                    </span>
                    <Input
                      id="documents"
                      type="file"
                      multiple
                      onChange={handleFileChange}
                      className="hidden"
                      accept=".pdf,.jpg,.jpeg,.png,.tiff"
                    />
                  </Label>
                  {files && (
                    <div className="mt-4">
                      <p className="text-sm text-gray-600">
                        {files.length} file(s) selected
                      </p>
                      <div className="mt-2 space-y-1">
                        {Array.from(files).map((file, index) => (
                          <p key={index} className="text-xs text-gray-500">
                            {file.name} ({(file.size / 1024 / 1024).toFixed(2)} MB)
                          </p>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>

            <div className="flex justify-center">
              <Button
                onClick={processKYC}
                disabled={loading || !customerData.full_name}
                size="lg"
                className="px-8"
              >
                {loading ? (
                  <>
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                    Processing KYC...
                  </>
                ) : (
                  <>
                    <Shield className="h-4 w-4 mr-2" />
                    Process KYC Request
                  </>
                )}
              </Button>
            </div>

            {error && (
              <Alert className="border-red-200 bg-red-50">
                <XCircle className="h-4 w-4" />
                <AlertDescription className="text-red-800">
                  {error}
                </AlertDescription>
              </Alert>
            )}
          </TabsContent>

          <TabsContent value="results" className="space-y-6">
            {result && (
              <>
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center justify-between">
                      <span>KYC Analysis Results</span>
                      <Badge variant="outline" className="text-sm">
                        Case ID: {result.case_id}
                      </Badge>
                    </CardTitle>
                    <CardDescription>
                      Completed on {new Date(result.timestamp).toLocaleString()}
                    </CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-6">
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                      <Card className="p-4">
                        <div className="flex items-center gap-2 mb-2">
                          <Search className="h-4 w-4 text-blue-600" />
                          <span className="font-medium">Database Check</span>
                        </div>
                        <p className="text-sm text-gray-600">{result.analysis_results.internal_database_check}</p>
                      </Card>
                      <Card className="p-4">
                        <div className="flex items-center gap-2 mb-2">
                          <FileText className="h-4 w-4 text-green-600" />
                          <span className="font-medium">Document Analysis</span>
                        </div>
                        <p className="text-sm text-gray-600">{result.analysis_results.document_analysis}</p>
                      </Card>
                      <Card className="p-4">
                        <div className="flex items-center gap-2 mb-2">
                          <Calculator className="h-4 w-4 text-purple-600" />
                          <span className="font-medium">Wealth Assessment</span>
                        </div>
                        <p className="text-sm text-gray-600">{result.analysis_results.wealth_assessment}</p>
                      </Card>
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <Shield className="h-5 w-5" />
                      Risk Assessment
                    </CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        {getRiskIcon(result.risk_assessment.risk_level)}
                        <span className="font-medium">Risk Level</span>
                      </div>
                      <Badge className={getRiskBadgeColor(result.risk_assessment.risk_level)}>
                        {result.risk_assessment.risk_level}
                      </Badge>
                    </div>
                    
                    <div className="flex items-center justify-between">
                      <span className="font-medium">Risk Score</span>
                      <span className="text-lg font-bold">{result.risk_assessment.risk_score}/100</span>
                    </div>

                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div
                        className={`h-2 rounded-full ${
                          result.risk_assessment.risk_level === 'LOW' ? 'bg-green-600' :
                          result.risk_assessment.risk_level === 'MEDIUM' ? 'bg-yellow-600' : 'bg-red-600'
                        }`}
                        style={{ width: `${result.risk_assessment.risk_score}%` }}
                      ></div>
                    </div>

                    <div>
                      <span className="font-medium">Recommendation</span>
                      <p className="text-sm text-gray-600 mt-1">{result.risk_assessment.recommendation}</p>
                    </div>

                    {result.risk_assessment.risk_factors.length > 0 && (
                      <div>
                        <span className="font-medium">Risk Factors</span>
                        <ul className="list-disc list-inside text-sm text-gray-600 mt-1">
                          {result.risk_assessment.risk_factors.map((factor, index) => (
                            <li key={index}>{factor}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <CardTitle>Recommendations</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <ul className="space-y-2">
                      {result.recommendations.map((rec, index) => (
                        <li key={index} className="flex items-start gap-2">
                          <CheckCircle className="h-4 w-4 text-green-600 mt-0.5 flex-shrink-0" />
                          <span className="text-sm">{rec}</span>
                        </li>
                      ))}
                    </ul>
                  </CardContent>
                </Card>
              </>
            )}
          </TabsContent>
        </Tabs>
      </div>
    </div>
  )
}

export default App
