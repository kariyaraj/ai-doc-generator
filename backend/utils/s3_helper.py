"""
AWS S3 integration for template storage and management.
Handles upload, download, and management of legal document templates.
"""

import boto3
import os
import uuid
import mimetypes
from typing import Optional, List, Dict, Any
from datetime import datetime
import logging
from botocore.exceptions import ClientError, NoCredentialsError
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class S3TemplateManager:
    """Manages legal document templates in AWS S3."""
    
    def __init__(self, bucket_name: str = None, region: str = 'us-east-1'):
        """
        Initialize S3 client and bucket configuration.
        
        Args:
            bucket_name: S3 bucket name (will use environment variable if not provided)
            region: AWS region
        """
        self.bucket_name = bucket_name or os.getenv('S3_BUCKET_NAME', 'legal-doc-templates')
        self.region = region
        
        try:
            # Initialize S3 client
            self.s3_client = boto3.client(
                's3',
                region_name=self.region,
                aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
                aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY')
            )
            
            # Test connection and create bucket if needed
            self._ensure_bucket_exists()
            logger.info(f"S3TemplateManager initialized with bucket: {self.bucket_name}")
            
        except NoCredentialsError:
            logger.error("AWS credentials not found. Please configure AWS credentials.")
            raise
        except Exception as e:
            logger.error(f"Failed to initialize S3 client: {str(e)}")
            raise
    
    def _ensure_bucket_exists(self):
        """Ensure the S3 bucket exists, create if it doesn't."""
        try:
            self.s3_client.head_bucket(Bucket=self.bucket_name)
            logger.info(f"Bucket {self.bucket_name} exists")
        except ClientError as e:
            error_code = int(e.response['Error']['Code'])
            if error_code == 404:
                # Bucket doesn't exist, create it
                try:
                    if self.region == 'us-east-1':
                        self.s3_client.create_bucket(Bucket=self.bucket_name)
                    else:
                        self.s3_client.create_bucket(
                            Bucket=self.bucket_name,
                            CreateBucketConfiguration={'LocationConstraint': self.region}
                        )
                    logger.info(f"Created bucket: {self.bucket_name}")
                except ClientError as create_error:
                    logger.error(f"Failed to create bucket: {str(create_error)}")
                    raise
            else:
                logger.error(f"Error accessing bucket: {str(e)}")
                raise
    
    def upload_template(self, file_path: str, template_name: str = None, 
                       metadata: Dict[str, str] = None) -> Dict[str, Any]:
        """
        Upload a template file to S3.
        
        Args:
            file_path: Local path to the template file
            template_name: Name for the template (will generate if not provided)
            metadata: Additional metadata to store with the template
            
        Returns:
            Dictionary with upload information
        """
        try:
            # Validate file exists
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"Template file not found: {file_path}")
            
            # Generate template name if not provided
            if not template_name:
                file_extension = Path(file_path).suffix
                template_name = f"template_{uuid.uuid4().hex}{file_extension}"
            
            # Prepare metadata
            upload_metadata = {
                'uploaded_at': datetime.utcnow().isoformat(),
                'original_filename': os.path.basename(file_path),
                'file_size': str(os.path.getsize(file_path))
            }
            
            if metadata:
                upload_metadata.update(metadata)
            
            # Determine content type
            content_type, _ = mimetypes.guess_type(file_path)
            if not content_type:
                content_type = 'application/octet-stream'
            
            # Upload to S3
            s3_key = f"templates/{template_name}"
            
            self.s3_client.upload_file(
                file_path,
                self.bucket_name,
                s3_key,
                ExtraArgs={
                    'ContentType': content_type,
                    'Metadata': upload_metadata
                }
            )
            
            logger.info(f"Successfully uploaded template: {template_name}")
            
            return {
                'template_id': template_name,
                's3_key': s3_key,
                'bucket': self.bucket_name,
                'url': f"s3://{self.bucket_name}/{s3_key}",
                'metadata': upload_metadata,
                'uploaded_at': upload_metadata['uploaded_at']
            }
            
        except Exception as e:
            logger.error(f"Failed to upload template: {str(e)}")
            raise
    
    def download_template(self, template_id: str, download_path: str) -> str:
        """
        Download a template from S3.
        
        Args:
            template_id: ID of the template to download
            download_path: Local path where to save the template
            
        Returns:
            Path to the downloaded file
        """
        try:
            s3_key = f"templates/{template_id}"
            
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(download_path), exist_ok=True)
            
            # Download from S3
            self.s3_client.download_file(
                self.bucket_name,
                s3_key,
                download_path
            )
            
            logger.info(f"Successfully downloaded template: {template_id} to {download_path}")
            return download_path
            
        except ClientError as e:
            if e.response['Error']['Code'] == 'NoSuchKey':
                raise FileNotFoundError(f"Template not found: {template_id}")
            else:
                logger.error(f"Failed to download template: {str(e)}")
                raise
        except Exception as e:
            logger.error(f"Failed to download template: {str(e)}")
            raise
    
    def list_templates(self, prefix: str = "") -> List[Dict[str, Any]]:
        """
        List all templates in S3 bucket.
        
        Args:
            prefix: Optional prefix to filter templates
            
        Returns:
            List of template information dictionaries
        """
        try:
            templates = []
            paginator = self.s3_client.get_paginator('list_objects_v2')
            
            page_iterator = paginator.paginate(
                Bucket=self.bucket_name,
                Prefix=f"templates/{prefix}"
            )
            
            for page in page_iterator:
                if 'Contents' in page:
                    for obj in page['Contents']:
                        # Get object metadata
                        try:
                            response = self.s3_client.head_object(
                                Bucket=self.bucket_name,
                                Key=obj['Key']
                            )
                            
                            template_id = obj['Key'].replace('templates/', '')
                            
                            template_info = {
                                'template_id': template_id,
                                's3_key': obj['Key'],
                                'size': obj['Size'],
                                'last_modified': obj['LastModified'].isoformat(),
                                'metadata': response.get('Metadata', {}),
                                'content_type': response.get('ContentType', 'unknown')
                            }
                            
                            templates.append(template_info)
                            
                        except ClientError as e:
                            logger.warning(f"Failed to get metadata for {obj['Key']}: {str(e)}")
                            continue
            
            logger.info(f"Found {len(templates)} templates")
            return templates
            
        except Exception as e:
            logger.error(f"Failed to list templates: {str(e)}")
            raise
    
    def delete_template(self, template_id: str) -> bool:
        """
        Delete a template from S3.
        
        Args:
            template_id: ID of the template to delete
            
        Returns:
            True if successful, False otherwise
        """
        try:
            s3_key = f"templates/{template_id}"
            
            self.s3_client.delete_object(
                Bucket=self.bucket_name,
                Key=s3_key
            )
            
            logger.info(f"Successfully deleted template: {template_id}")
            return True
            
        except ClientError as e:
            logger.error(f"Failed to delete template: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"Failed to delete template: {str(e)}")
            return False
    
    def get_template_metadata(self, template_id: str) -> Dict[str, Any]:
        """
        Get metadata for a specific template.
        
        Args:
            template_id: ID of the template
            
        Returns:
            Template metadata dictionary
        """
        try:
            s3_key = f"templates/{template_id}"
            
            response = self.s3_client.head_object(
                Bucket=self.bucket_name,
                Key=s3_key
            )
            
            return {
                'template_id': template_id,
                's3_key': s3_key,
                'size': response['ContentLength'],
                'last_modified': response['LastModified'].isoformat(),
                'content_type': response['ContentType'],
                'metadata': response.get('Metadata', {}),
                'etag': response['ETag']
            }
            
        except ClientError as e:
            if e.response['Error']['Code'] == 'NoSuchKey':
                raise FileNotFoundError(f"Template not found: {template_id}")
            else:
                logger.error(f"Failed to get template metadata: {str(e)}")
                raise
        except Exception as e:
            logger.error(f"Failed to get template metadata: {str(e)}")
            raise
    
    def generate_presigned_url(self, template_id: str, expiration: int = 3600) -> str:
        """
        Generate a presigned URL for template download.
        
        Args:
            template_id: ID of the template
            expiration: URL expiration time in seconds (default: 1 hour)
            
        Returns:
            Presigned URL string
        """
        try:
            s3_key = f"templates/{template_id}"
            
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': self.bucket_name, 'Key': s3_key},
                ExpiresIn=expiration
            )
            
            return url
            
        except Exception as e:
            logger.error(f"Failed to generate presigned URL: {str(e)}")
            raise
    
    def copy_template(self, source_template_id: str, new_template_id: str, 
                     new_metadata: Dict[str, str] = None) -> Dict[str, Any]:
        """
        Copy an existing template to a new template.
        
        Args:
            source_template_id: ID of the source template
            new_template_id: ID for the new template
            new_metadata: Metadata for the new template
            
        Returns:
            Information about the copied template
        """
        try:
            source_key = f"templates/{source_template_id}"
            dest_key = f"templates/{new_template_id}"
            
            # Get source metadata
            source_info = self.get_template_metadata(source_template_id)
            
            # Prepare copy metadata
            copy_metadata = source_info['metadata'].copy()
            copy_metadata['copied_from'] = source_template_id
            copy_metadata['copied_at'] = datetime.utcnow().isoformat()
            
            if new_metadata:
                copy_metadata.update(new_metadata)
            
            # Copy object
            self.s3_client.copy_object(
                Bucket=self.bucket_name,
                CopySource={'Bucket': self.bucket_name, 'Key': source_key},
                Key=dest_key,
                Metadata=copy_metadata,
                MetadataDirective='REPLACE',
                ContentType=source_info['content_type']
            )
            
            logger.info(f"Successfully copied template: {source_template_id} -> {new_template_id}")
            
            return {
                'template_id': new_template_id,
                's3_key': dest_key,
                'bucket': self.bucket_name,
                'metadata': copy_metadata,
                'copied_from': source_template_id
            }
            
        except Exception as e:
            logger.error(f"Failed to copy template: {str(e)}")
            raise

class ProcessedDocumentManager:
    """Manages processed documents in S3."""
    
    def __init__(self, bucket_name: str = None, region: str = 'us-east-1'):
        """Initialize with same S3 setup as template manager."""
        self.template_manager = S3TemplateManager(bucket_name, region)
        self.s3_client = self.template_manager.s3_client
        self.bucket_name = self.template_manager.bucket_name
    
    def save_processed_document(self, file_path: str, document_id: str = None,
                               metadata: Dict[str, str] = None) -> Dict[str, Any]:
        """Save a processed document to S3."""
        try:
            if not document_id:
                file_extension = Path(file_path).suffix
                document_id = f"processed_{uuid.uuid4().hex}{file_extension}"
            
            # Prepare metadata
            upload_metadata = {
                'processed_at': datetime.utcnow().isoformat(),
                'original_filename': os.path.basename(file_path),
                'file_size': str(os.path.getsize(file_path)),
                'document_type': 'processed'
            }
            
            if metadata:
                upload_metadata.update(metadata)
            
            # Determine content type
            content_type, _ = mimetypes.guess_type(file_path)
            if not content_type:
                content_type = 'application/octet-stream'
            
            # Upload to S3 in processed folder
            s3_key = f"processed/{document_id}"
            
            self.s3_client.upload_file(
                file_path,
                self.bucket_name,
                s3_key,
                ExtraArgs={
                    'ContentType': content_type,
                    'Metadata': upload_metadata
                }
            )
            
            logger.info(f"Successfully saved processed document: {document_id}")
            
            return {
                'document_id': document_id,
                's3_key': s3_key,
                'bucket': self.bucket_name,
                'url': f"s3://{self.bucket_name}/{s3_key}",
                'metadata': upload_metadata
            }
            
        except Exception as e:
            logger.error(f"Failed to save processed document: {str(e)}")
            raise
    
    def get_processed_document(self, document_id: str, download_path: str) -> str:
        """Download a processed document from S3."""
        try:
            s3_key = f"processed/{document_id}"
            
            os.makedirs(os.path.dirname(download_path), exist_ok=True)
            
            self.s3_client.download_file(
                self.bucket_name,
                s3_key,
                download_path
            )
            
            return download_path
            
        except Exception as e:
            logger.error(f"Failed to get processed document: {str(e)}")
            raise

# Convenience functions
def get_s3_manager() -> S3TemplateManager:
    """Get a configured S3 template manager."""
    return S3TemplateManager()

def get_document_manager() -> ProcessedDocumentManager:
    """Get a configured processed document manager."""
    return ProcessedDocumentManager()