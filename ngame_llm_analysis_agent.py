#!/usr/bin/env python3
"""
NGAME LLM Analysis Agent
Uses RAG/Ollama LLM to match accounts with Misappropriated Assets taxonomy
"""

import os
import json
import logging
import re
import requests
from datetime import datetime
from typing import Dict, List, Any, Optional

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class NGameLLMAnalysisAgent:
    """
    NGAME LLM Analysis Agent for fraud analysis flow.
    Uses RAG/Ollama LLM to analyze misappropriation risks.
    """
    
    def __init__(self):
        self.name = "NGameLLMAnalysisAgent"
        self.ollama_base_url = (
            os.environ.get("NGAME_OLLAMA_URL")
            or os.environ.get("OLLAMA_HOST")
            or "http://localhost:11434"
        ).rstrip("/")
        # Must match a tag from `ollama list`. Override without editing code:
        #   export NGAME_OLLAMA_MODEL=qwen2.5:14b
        self.model_name = (
            os.environ.get("NGAME_OLLAMA_MODEL")
            or os.environ.get("OLLAMA_MODEL")
            or "llama3.1:8b"
        )
        
        logger.info(f"🤖 {self.name} initialized (model={self.model_name})")
    
    def analyze_misappropriation_risks(self, account_mappings: List[Dict[str, Any]], taxonomy_file: str) -> Dict[str, Any]:
        """
        Analyze misappropriation risks using RAG/Ollama LLM.
        Implements Requirement 6 from Chart 2.

        Opt-in deep-agent path: set USE_DEEP_AGENT=1 (or NGAME_USE_DEEP_AGENT=1).
        Default remains this classic one-shot taxonomy → rating flow.
        """
        logger.info(f"🤖 {self.name}: Analyzing misappropriation risks with LLM")

        try:
            from ngame_deep_agent.runner import (
                analyze_misappropriation_risks as deep_analyze,
                is_deep_agent_enabled,
            )
        except Exception as import_err:
            deep_analyze = None  # type: ignore
            is_deep_agent_enabled = lambda: False  # type: ignore
            logger.debug(f"{self.name}: deep-agent package unavailable ({import_err})")

        if deep_analyze is not None and is_deep_agent_enabled():
            logger.info(f"🤖 {self.name}: USE_DEEP_AGENT enabled — trying deep-agent path")
            try:
                deep_result = deep_analyze(
                    account_mappings,
                    taxonomy_file,
                    llm_agent=self,
                )
                if deep_result.get("success"):
                    return deep_result
                logger.warning(
                    f"⚠️ {self.name}: deep-agent path unsuccessful "
                    f"({deep_result.get('error', 'unknown')}); falling back to classic"
                )
            except Exception as deep_err:
                logger.warning(
                    f"⚠️ {self.name}: deep-agent path error ({deep_err}); falling back to classic"
                )
        
        try:
            # Load asset misappropriation taxonomy
            taxonomy = self._load_misappropriation_taxonomy(taxonomy_file)
            
            if not taxonomy:
                return {
                    'success': False,
                    'error': f'Failed to load misappropriation taxonomy from {taxonomy_file}'
                }
            
            # Analyze each account mapping
            matches = []
            risk_assessments = []
            
            for mapping in account_mappings:
                transaction_type = mapping['transaction_type']
                accounts = mapping['accounts']
                
                logger.info(f"🔍 Analyzing {len(accounts)} accounts for {transaction_type}")
                
                for account in accounts:
                    # Analyze account with LLM
                    analysis_result = self._analyze_account_with_llm(account, taxonomy, transaction_type)
                    
                    if analysis_result['success']:
                        matches.extend(analysis_result['matches'])
                        risk_assessments.append(analysis_result['risk_assessment'])
            
            # Calculate overall risk assessment
            overall_risk = self._calculate_overall_risk(risk_assessments)
            
            result = {
                'success': True,
                'matches': matches,
                'risk_assessments': risk_assessments,
                'overall_risk': overall_risk,
                'judgment_path': 'classic',
                'analysis_timestamp': datetime.now().isoformat()
            }
            
            logger.info(f"✅ {self.name}: LLM analysis completed successfully")
            logger.info(f"📊 Found {len(matches)} potential misappropriation matches")
            logger.info(f"🎯 Overall risk level: {overall_risk['risk_level']}")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ {self.name}: LLM analysis failed - {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _load_misappropriation_taxonomy(self, taxonomy_file: str) -> Dict[str, Any]:
        """Load asset misappropriation taxonomy from TTL file."""
        logger.info(f"📚 {self.name}: Loading misappropriation taxonomy from {taxonomy_file}")
        
        try:
            from rdflib import Graph
            from rdflib.namespace import RDF, RDFS, OWL
            
            g = Graph()
            g.parse(taxonomy_file, format="turtle")

            # Hand transcription of the ACFE asset-misappropriation tree.
            ontology_ns = "http://www.semanticweb.org/ronturner/ontologies/2025/6/untitled-ontology-6"
            taxonomy = {
                'misappropriation_types': {},
                'risk_indicators': {},
                'total_types': 0
            }

            for class_uri in g.subjects(RDF.type, OWL.Class):
                uri = str(class_uri)
                if not uri.startswith(ontology_ns):
                    continue
                class_name = uri.rsplit("#", 1)[-1].rsplit("/", 1)[-1]
                props = {}
                parent = next(g.objects(class_uri, RDFS.subClassOf), None)
                if parent is not None:
                    parent_uri = str(parent)
                    props["parent"] = parent_uri.rsplit("#", 1)[-1].rsplit("/", 1)[-1]
                comment = next(g.objects(class_uri, RDFS.comment), None)
                if comment is not None:
                    props["description"] = str(comment)
                taxonomy['misappropriation_types'][class_name] = {
                    'uri': uri,
                    'properties': props
                }

            taxonomy['total_types'] = len(taxonomy['misappropriation_types'])
            
            logger.info(f"✅ {self.name}: Loaded {taxonomy['total_types']} misappropriation types")
            return taxonomy
            
        except Exception as e:
            logger.error(f"❌ {self.name}: Error loading misappropriation taxonomy: {e}")
            return {}
    
    def _analyze_account_with_llm(self, account: Dict[str, Any], taxonomy: Dict[str, Any], transaction_type: str) -> Dict[str, Any]:
        """Analyze a single account with LLM against misappropriation taxonomy."""
        logger.info(f"🤖 {self.name}: Analyzing account {account['name']} with LLM")
        
        try:
            # Prepare account information for LLM analysis
            account_info = self._prepare_account_info(account, transaction_type)
            
            # Prepare taxonomy information for LLM
            taxonomy_info = self._prepare_taxonomy_info(taxonomy)
            
            # Create LLM prompt
            prompt = self._create_analysis_prompt(account_info, taxonomy_info)
            
            # Query LLM
            llm_response = self._query_ollama_llm(prompt)
            
            if not llm_response['success']:
                return {
                    'success': False,
                    'error': llm_response['error'],
                    'matches': [],
                    'risk_assessment': None
                }
            
            # Parse LLM response
            analysis_result = self._parse_llm_response(llm_response['response'], account, taxonomy)
            
            return {
                'success': True,
                'matches': analysis_result['matches'],
                'risk_assessment': analysis_result['risk_assessment']
            }
            
        except Exception as e:
            logger.error(f"❌ {self.name}: Error analyzing account {account['name']}: {e}")
            return {
                'success': False,
                'error': str(e),
                'matches': [],
                'risk_assessment': None
            }
    
    def _prepare_account_info(self, account: Dict[str, Any], transaction_type: str) -> str:
        """Prepare account information for LLM analysis."""
        account_info = f"Account: {account['name']}\n"
        account_info += f"Type: {account['type']}\n"
        account_info += f"Transaction Type: {transaction_type}\n"
        
        # Add relevant properties
        properties = account['properties']
        if properties.get('AccountSubType'):
            account_info += f"Subtype: {properties['AccountSubType']}\n"
        if properties.get('Description'):
            account_info += f"Description: {properties['Description']}\n"
        if properties.get('Balance'):
            account_info += f"Balance: {properties['Balance']}\n"
        
        return account_info
    
    def _prepare_taxonomy_info(self, taxonomy: Dict[str, Any]) -> str:
        """Prepare taxonomy information for LLM analysis."""
        taxonomy_info = "Asset Misappropriation Types:\n"
        
        for misapp_type, data in taxonomy['misappropriation_types'].items():
            taxonomy_info += f"- {misapp_type}\n"
            
            # Add relevant properties
            properties = data['properties']
            if properties.get('parent'):
                taxonomy_info += f"  Parent: {properties['parent']}\n"
            if properties.get('description'):
                taxonomy_info += f"  Description: {properties['description']}\n"
            if properties.get('riskLevel'):
                taxonomy_info += f"  Risk Level: {properties['riskLevel']}\n"
            if properties.get('indicators'):
                taxonomy_info += f"  Indicators: {properties['indicators']}\n"
        
        return taxonomy_info
    
    def _create_analysis_prompt(self, account_info: str, taxonomy_info: str) -> str:
        """Create LLM prompt for misappropriation analysis."""
        prompt = f"""
You are a fraud detection expert analyzing QuickBooks accounts for potential asset misappropriation risks.

Account Information:
{account_info}

Asset Misappropriation Taxonomy:
{taxonomy_info}

Please analyze this account for potential misappropriation risks. Consider:
1. Does this account type typically involve cash or assets that could be misappropriated?
2. Are there any red flags in the account properties?
3. How does this account relate to the transaction type being analyzed?
4. What misappropriation types from the taxonomy might apply? Use the type names exactly as listed.

Provide your analysis in the following JSON format:
{{
    "risk_level": "HIGH|MEDIUM|LOW",
    "confidence": 0.0-1.0,
    "misappropriation_types": ["type1", "type2"],
    "risk_indicators": ["indicator1", "indicator2"],
    "explanation": "Detailed explanation of the risk assessment"
}}

Focus on identifying specific misappropriation types from the taxonomy that could apply to this account.

Return only the JSON object. Do not wrap it in markdown fences and do not add prose before or after it.
"""
        return prompt
    
    def _query_ollama_llm(self, prompt: str) -> Dict[str, Any]:
        """Query Ollama LLM for analysis."""
        logger.info(f"🤖 {self.name}: Querying Ollama LLM")
        
        try:
            # Check if Ollama is running
            if not self._check_ollama_status():
                return {
                    'success': False,
                    'error': 'Ollama is not running or not accessible'
                }
            
            # Prepare request
            url = f"{self.ollama_base_url}/api/generate"
            payload = {
                "model": self.model_name,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.1,
                    "top_p": 0.9,
                    "max_tokens": 1000
                }
            }
            
            # Make request
            response = requests.post(url, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            llm_response = result.get('response', '')
            
            logger.info(f"✅ {self.name}: LLM query completed successfully")
            
            return {
                'success': True,
                'response': llm_response
            }
            
        except Exception as e:
            err = str(e)
            if "404" in err:
                err = (
                    f"{err} — model '{self.model_name}' not found on Ollama. "
                    f"Run `ollama list`, then either `ollama pull {self.model_name}` "
                    f"or `export NGAME_OLLAMA_MODEL=<tag-from-list>`."
                )
            logger.error(f"❌ {self.name}: Error querying Ollama LLM: {err}")
            return {
                'success': False,
                'error': err
            }
    
    def _check_ollama_status(self) -> bool:
        """Check if Ollama is running and accessible."""
        try:
            response = requests.get(f"{self.ollama_base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def _canonical_type_name(self, raw: Any, taxonomy: Dict[str, Any]) -> Optional[str]:
        """Keep a model answer only when it names a class in the loaded taxonomy."""
        types = taxonomy.get("misappropriation_types") or {}
        text = str(raw).strip()
        if text in types:
            return text
        folded = text.replace(" ", "_")
        lookup = {name.lower(): name for name in types}
        return lookup.get(folded.lower())

    def _coerce_confidence(self, raw: Any, default: float = 0.5) -> float:
        try:
            value = float(raw)
            if value > 1.0 and value <= 100.0:
                value = value / 100.0
            return max(0.0, min(1.0, value))
        except (TypeError, ValueError):
            return default

    def _coerce_str_list(self, raw: Any) -> List[str]:
        if raw is None:
            return []
        if isinstance(raw, str):
            raw = raw.strip()
            if not raw:
                return []
            try:
                parsed = json.loads(raw)
                if isinstance(parsed, list):
                    return [str(x).strip() for x in parsed if str(x).strip()]
            except json.JSONDecodeError:
                pass
            return [part.strip() for part in re.split(r"[,;]", raw) if part.strip()]
        if isinstance(raw, list):
            return [str(x).strip() for x in raw if str(x).strip()]
        return []

    def _normalize_risk_level(self, raw: Any, default: str = "LOW") -> str:
        if raw is None:
            return default
        text = str(raw).strip().upper()
        for level in ("HIGH", "MEDIUM", "LOW"):
            if text == level or text.startswith(level):
                return level
        labeled = re.search(
            r"(?:risk[_\s-]*level|overall[_\s-]*risk)\s*[:=\-]\s*[\"']?(HIGH|MEDIUM|LOW)",
            str(raw),
            re.IGNORECASE,
        )
        if labeled:
            return labeled.group(1).upper()
        return default

    def _strip_json_code_fences(self, text: str) -> str:
        fenced = re.search(r"```(?:json)?\s*([\s\S]*?)```", text, re.IGNORECASE)
        return fenced.group(1).strip() if fenced else text

    def _iter_balanced_json_objects(self, text: str) -> List[str]:
        """Find {...} substrings with string-aware brace matching (prefer later blocks)."""
        candidates: List[str] = []
        i = 0
        while i < len(text):
            if text[i] != "{":
                i += 1
                continue
            depth = 0
            in_string = False
            escape = False
            start = i
            for j in range(i, len(text)):
                ch = text[j]
                if in_string:
                    if escape:
                        escape = False
                    elif ch == "\\":
                        escape = True
                    elif ch == '"':
                        in_string = False
                    continue
                if ch == '"':
                    in_string = True
                elif ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        candidates.append(text[start : j + 1])
                        i = j + 1
                        break
            else:
                i += 1
        return candidates

    def _normalize_analysis_dict(self, data: Dict[str, Any]) -> Dict[str, Any]:
        lower = {str(k).lower(): v for k, v in data.items()}
        explanation = lower.get("explanation")
        if explanation is None:
            explanation = ""
        return {
            "risk_level": self._normalize_risk_level(lower.get("risk_level")),
            "confidence": self._coerce_confidence(lower.get("confidence")),
            "misappropriation_types": self._coerce_str_list(lower.get("misappropriation_types")),
            "risk_indicators": self._coerce_str_list(lower.get("risk_indicators")),
            "explanation": str(explanation).strip(),
        }

    def _types_mentioned_in_text(self, text: str, taxonomy: Dict[str, Any]) -> List[str]:
        names = list((taxonomy.get("misappropriation_types") or {}).keys())
        found: List[str] = []
        for name in names:
            if name in text:
                found.append(name)
                continue
            spaced = name.replace("_", " ")
            if spaced in text:
                found.append(name)
        return found

    def _parse_analysis_payload(
        self, response: str, taxonomy: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Turn model text into normalized analysis fields (JSON first, then labels)."""
        text = response.strip()
        stripped = self._strip_json_code_fences(text)
        for candidate in reversed(self._iter_balanced_json_objects(stripped)):
            try:
                data = json.loads(candidate)
            except json.JSONDecodeError:
                continue
            if isinstance(data, dict):
                normalized = self._normalize_analysis_dict(data)
                if not normalized["misappropriation_types"]:
                    normalized["misappropriation_types"] = self._types_mentioned_in_text(
                        candidate, taxonomy
                    )
                if normalized["explanation"] or normalized["misappropriation_types"]:
                    return normalized
        fallback = self._parse_text_response(text, taxonomy)
        if not fallback["misappropriation_types"]:
            fallback["misappropriation_types"] = self._types_mentioned_in_text(text, taxonomy)
        return fallback

    def _parse_llm_response(self, response: str, account: Dict[str, Any], taxonomy: Dict[str, Any]) -> Dict[str, Any]:
        """Parse LLM response and extract matches and risk assessment."""
        logger.info(f"📊 {self.name}: Parsing LLM response")
        
        try:
            analysis_data = self._parse_analysis_payload(response, taxonomy)
            
            # Extract matches
            matches = []
            misappropriation_types = analysis_data.get('misappropriation_types', [])
            
            for misapp_type in misappropriation_types:
                canonical = self._canonical_type_name(misapp_type, taxonomy)
                if canonical:
                    match = {
                        'account_name': account['name'],
                        'account_type': account['type'],
                        'misappropriation_type': canonical,
                        'confidence': analysis_data.get('confidence', 0.5),
                        'risk_indicators': analysis_data.get('risk_indicators', []),
                        'explanation': analysis_data.get('explanation', '')
                    }
                    matches.append(match)
            
            # Create risk assessment
            risk_level = self._normalize_risk_level(analysis_data.get('risk_level'))
            confidence = self._coerce_confidence(analysis_data.get('confidence'))
            explanation = analysis_data.get('explanation') or response.strip()

            risk_assessment = {
                'account_name': account['name'],
                'risk_level': risk_level,
                'confidence': confidence,
                'matches_count': len(matches),
                'explanation': explanation
            }
            
            return {
                'matches': matches,
                'risk_assessment': risk_assessment
            }
            
        except Exception as e:
            logger.error(f"❌ {self.name}: Error parsing LLM response: {e}")
            return {
                'matches': [],
                'risk_assessment': {
                    'account_name': account['name'],
                    'risk_level': 'UNKNOWN',
                    'confidence': 0.0,
                    'matches_count': 0,
                    'explanation': f'Error parsing response: {str(e)}'
                }
            }
    
    def _parse_text_response(
        self, response: str, taxonomy: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Parse labeled prose when the model did not return clean JSON."""
        risk_level = 'LOW'
        confidence = 0.5
        misappropriation_types: List[str] = []
        risk_indicators: List[str] = []
        explanation = response

        labeled_risk = re.search(
            r"(?:\*\*)?(?:Risk Level|Overall Risk)(?:\*\*)?\s*[:=\-]\s*\**\s*(HIGH|MEDIUM|LOW)\b",
            response,
            re.IGNORECASE,
        )
        if labeled_risk:
            risk_level = labeled_risk.group(1).upper()
        else:
            jsonish_risk = re.search(
                r'"risk_level"\s*:\s*"(HIGH|MEDIUM|LOW)"',
                response,
                re.IGNORECASE,
            )
            if jsonish_risk:
                risk_level = jsonish_risk.group(1).upper()

        confidence_match = re.search(
            r'(?:\*\*)?(?:Confidence|"confidence")(?:\*\*)?\s*[:=]\s*(\d+\.?\d*)',
            response,
            re.IGNORECASE,
        )
        if confidence_match:
            confidence = self._coerce_confidence(confidence_match.group(1))

        types_block = re.search(
            r"(?:\*\*)?(?:Misappropriation Types|misappropriation_types)(?:\*\*)?\s*[:=\-]\s*(\[[^\]]+\])",
            response,
            re.IGNORECASE | re.DOTALL,
        )
        if types_block:
            misappropriation_types = self._coerce_str_list(types_block.group(1))

        indicators_block = re.search(
            r"(?:\*\*)?(?:Risk Indicators|risk_indicators)(?:\*\*)?\s*[:=\-]\s*(\[[^\]]+\])",
            response,
            re.IGNORECASE | re.DOTALL,
        )
        if indicators_block:
            risk_indicators = self._coerce_str_list(indicators_block.group(1))

        return {
            'risk_level': risk_level,
            'confidence': confidence,
            'misappropriation_types': misappropriation_types,
            'risk_indicators': risk_indicators,
            'explanation': explanation
        }
    
    def _calculate_overall_risk(self, risk_assessments: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate overall risk assessment from individual assessments."""
        if not risk_assessments:
            return {
                'risk_level': 'LOW',
                'confidence': 0.0,
                'total_assessments': 0,
                'high_risk_count': 0,
                'medium_risk_count': 0,
                'low_risk_count': 0
            }
        
        high_count = sum(1 for assessment in risk_assessments if assessment['risk_level'] == 'HIGH')
        medium_count = sum(1 for assessment in risk_assessments if assessment['risk_level'] == 'MEDIUM')
        low_count = sum(1 for assessment in risk_assessments if assessment['risk_level'] == 'LOW')
        
        # Determine overall risk level
        if high_count > 0:
            overall_risk = 'HIGH'
        elif medium_count > 0:
            overall_risk = 'MEDIUM'
        else:
            overall_risk = 'LOW'
        
        # Calculate average confidence
        avg_confidence = sum(assessment['confidence'] for assessment in risk_assessments) / len(risk_assessments)
        
        return {
            'risk_level': overall_risk,
            'confidence': avg_confidence,
            'total_assessments': len(risk_assessments),
            'high_risk_count': high_count,
            'medium_risk_count': medium_count,
            'low_risk_count': low_count
        }
    
    def save_llm_analysis_results(self, llm_result: Dict[str, Any], output_file: str = "llm_analysis_results.json"):
        """Save LLM analysis results to file."""
        try:
            with open(output_file, 'w') as f:
                json.dump(llm_result, f, indent=2, default=str)
            
            logger.info(f"💾 LLM analysis results saved to {output_file}")
            
        except Exception as e:
            logger.error(f"❌ Failed to save LLM analysis results: {str(e)}")

def main():
    """Main function for testing the LLM analysis agent."""
    print("🚀 NGAME LLM Analysis Agent Test")
    print("=" * 50)
    
    # Initialize agent
    agent = NGameLLMAnalysisAgent()
    
    # Create test account mappings
    test_account_mappings = [
        {
            'anomaly': {'transaction_type': 'Customers', 'percent_deviation': 166.67},
            'transaction_type': 'Customers',
            'accounts': [
                {
                    'name': 'Accounts Receivable',
                    'type': 'Accounts Receivable',
                    'properties': {'AccountSubType': 'AccountsReceivable', 'Balance': 50000}
                }
            ],
            'account_count': 1
        }
    ]
    
    # Analyze misappropriation risks
    result = agent.analyze_misappropriation_risks(test_account_mappings, "Asset_Misappropriation.ttl")
    
    if result['success']:
        print(f"\n✅ LLM analysis completed successfully!")
        print(f"📊 Found {len(result['matches'])} potential matches")
        print(f"🎯 Overall risk level: {result['overall_risk']['risk_level']}")
        print(f"📊 Confidence: {result['overall_risk']['confidence']:.2f}")
        
        # Save results
        agent.save_llm_analysis_results(result)
        
        return True
    else:
        print(f"\n❌ LLM analysis failed: {result.get('error', 'Unknown error')}")
        return False

if __name__ == "__main__":
    main()
