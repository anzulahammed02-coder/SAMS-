"""
Data Import System for Smart Agriculture Assistant
Support for Excel, CSV imports with validation
"""

import streamlit as st
import pandas as pd
import io
import json
from datetime import datetime

class DataImporter:
    """Handle data imports from various formats"""
    
    def __init__(self):
        self.supported_formats = ['csv', 'xlsx', 'xls', 'json']
    
    def import_file(self, uploaded_file):
        """
        Import data from uploaded file
        
        Returns:
            DataFrame or dict
        """
        file_extension = uploaded_file.name.split('.')[-1].lower()
        
        if file_extension == 'csv':
            return self.import_csv(uploaded_file)
        elif file_extension in ['xlsx', 'xls']:
            return self.import_excel(uploaded_file)
        elif file_extension == 'json':
            return self.import_json(uploaded_file)
        else:
            raise ValueError(f"Unsupported file format: {file_extension}")
    
    def import_csv(self, uploaded_file):
        """Import CSV file"""
        try:
            df = pd.read_csv(uploaded_file)
            return df
        except Exception as e:
            raise Exception(f"Error reading CSV: {str(e)}")
    
    def import_excel(self, uploaded_file):
        """Import Excel file"""
        try:
            # Read all sheets
            xl_file = pd.ExcelFile(uploaded_file)
            sheets = {}
            
            for sheet_name in xl_file.sheet_names:
                sheets[sheet_name] = pd.read_excel(uploaded_file, sheet_name=sheet_name)
            
            # If only one sheet, return just the DataFrame
            if len(sheets) == 1:
                return list(sheets.values())[0]
            
            return sheets
        except Exception as e:
            raise Exception(f"Error reading Excel: {str(e)}")
    
    def import_json(self, uploaded_file):
        """Import JSON file"""
        try:
            data = json.load(uploaded_file)
            
            # Try to convert to DataFrame if possible
            if isinstance(data, list):
                return pd.DataFrame(data)
            elif isinstance(data, dict) and all(isinstance(v, list) for v in data.values()):
                return pd.DataFrame(data)
            
            return data
        except Exception as e:
            raise Exception(f"Error reading JSON: {str(e)}")
    
    def validate_data(self, df, required_columns):
        """
        Validate imported data
        
        Args:
            df: DataFrame to validate
            required_columns: List of required column names
            
        Returns:
            tuple: (is_valid, missing_columns, error_message)
        """
        if not isinstance(df, pd.DataFrame):
            return False, [], "Data is not in tabular format"
        
        df_columns = set(df.columns)
        required_set = set(required_columns)
        missing = required_set - df_columns
        
        if missing:
            return False, list(missing), f"Missing columns: {', '.join(missing)}"
        
        return True, [], "Data is valid"
    
    def clean_data(self, df):
        """Clean and prepare imported data"""
        # Remove empty rows
        df = df.dropna(how='all')
        
        # Strip whitespace from string columns
        for col in df.select_dtypes(include=['object']).columns:
            df[col] = df[col].str.strip() if df[col].dtype == 'object' else df[col]
        
        # Reset index
        df = df.reset_index(drop=True)
        
        return df
    
    def preview_data(self, df, n_rows=10):
        """Preview first n rows of data"""
        return df.head(n_rows)


def show_data_import_ui():
    """Display data import interface"""
    st.markdown("### 📊 Data Import")
    
    importer = DataImporter()
    
    # File uploader
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=['csv', 'xlsx', 'xls', 'json'],
        help="Upload CSV, Excel, or JSON file"
    )
    
    if uploaded_file:
        try:
            # Import data
            with st.spinner("Importing data..."):
                data = importer.import_file(uploaded_file)
            
            st.success(f"✅ File imported successfully: {uploaded_file.name}")
            
            # Handle multiple sheets (Excel)
            if isinstance(data, dict):
                st.info(f"📑 Excel file with {len(data)} sheets")
                
                selected_sheet = st.selectbox("Select Sheet", list(data.keys()))
                df = data[selected_sheet]
            else:
                df = data
            
            # Display data info
            st.markdown("#### 📋 Data Overview")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Rows", len(df))
            with col2:
                st.metric("Columns", len(df.columns))
            with col3:
                st.metric("Memory", f"{df.memory_usage(deep=True).sum() / 1024:.1f} KB")
            with col4:
                duplicates = df.duplicated().sum()
                st.metric("Duplicates", duplicates)
            
            # Preview data
            st.markdown("#### 👁️ Data Preview")
            n_preview = st.slider("Preview rows", 5, 50, 10)
            st.dataframe(df.head(n_preview), use_container_width=True)
            
            # Data cleaning options
            st.markdown("#### 🧹 Data Cleaning")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                remove_duplicates = st.checkbox("Remove duplicate rows")
            with col2:
                remove_empty = st.checkbox("Remove empty rows", value=True)
            with col3:
                strip_whitespace = st.checkbox("Strip whitespace", value=True)
            
            if st.button("🧹 Clean Data", type="primary"):
                if remove_duplicates:
                    before = len(df)
                    df = df.drop_duplicates()
                    st.info(f"Removed {before - len(df)} duplicate rows")
                
                if remove_empty:
                    before = len(df)
                    df = df.dropna(how='all')
                    st.info(f"Removed {before - len(df)} empty rows")
                
                if strip_whitespace:
                    df = importer.clean_data(df)
                    st.success("✅ Data cleaned!")
            
            # Import templates
            st.markdown("---")
            st.markdown("#### 📥 Import To")
            
            import_type = st.selectbox(
                "Select data type",
                ["Fields", "Transactions", "Products", "Sensors", "Custom"]
            )
            
            # Define required columns for each type
            required_columns = {
                "Fields": ['name', 'crop', 'area'],
                "Transactions": ['date', 'type', 'amount', 'category'],
                "Products": ['name', 'quantity', 'price'],
                "Sensors": ['name', 'type', 'location'],
                "Custom": []
            }
            
            if import_type != "Custom":
                required = required_columns[import_type]
                st.info(f"Required columns: {', '.join(required)}")
                
                # Validate
                is_valid, missing, error_msg = importer.validate_data(df, required)
                
                if is_valid:
                    st.success("✅ Data structure is valid!")
                else:
                    st.error(f"❌ {error_msg}")
                    st.warning(f"Please ensure your data has these columns: {', '.join(required)}")
            
            # Column mapping
            st.markdown("#### 🔗 Column Mapping")
            
            if import_type != "Custom":
                mapping = {}
                cols = st.columns(len(required))
                
                for idx, req_col in enumerate(required):
                    with cols[idx]:
                        mapping[req_col] = st.selectbox(
                            f"Map to '{req_col}'",
                            [''] + list(df.columns),
                            key=f"map_{req_col}"
                        )
            
            # Import button
            if st.button("📥 Import Data", type="primary", use_container_width=True):
                try:
                    # Store in session state
                    st.session_state[f'imported_{import_type.lower()}'] = df
                    st.success(f"✅ {len(df)} records imported successfully!")
                    st.balloons()
                    
                    # Show summary
                    st.markdown("#### 📊 Import Summary")
                    st.json({
                        'type': import_type,
                        'records': len(df),
                        'timestamp': datetime.now().isoformat()
                    })
                    
                except Exception as e:
                    st.error(f"❌ Import failed: {str(e)}")
            
            # Export processed data
            st.markdown("---")
            st.markdown("#### 💾 Export Processed Data")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                csv = df.to_csv(index=False)
                st.download_button(
                    "📥 Download CSV",
                    csv,
                    f"processed_{datetime.now().strftime('%Y%m%d')}.csv",
                    "text/csv",
                    use_container_width=True
                )
            
            with col2:
                # Excel download
                buffer = io.BytesIO()
                with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                    df.to_excel(writer, index=False, sheet_name='Data')
                
                st.download_button(
                    "📥 Download Excel",
                    buffer.getvalue(),
                    f"processed_{datetime.now().strftime('%Y%m%d')}.xlsx",
                    "application/vnd.ms-excel",
                    use_container_width=True
                )
            
            with col3:
                json_str = df.to_json(orient='records', indent=2)
                st.download_button(
                    "📥 Download JSON",
                    json_str,
                    f"processed_{datetime.now().strftime('%Y%m%d')}.json",
                    "application/json",
                    use_container_width=True
                )
                
        except Exception as e:
            st.error(f"❌ Error importing file: {str(e)}")
    
    else:
        # Show templates
        st.markdown("---")
        st.markdown("#### 📄 Download Templates")
        st.info("Download sample templates to see the required format")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Fields template
            fields_template = pd.DataFrame({
                'name': ['North Field', 'South Field'],
                'crop': ['Rice', 'Wheat'],
                'area': [5.5, 8.2],
                'status': ['Growing', 'Harvested']
            })
            
            csv_fields = fields_template.to_csv(index=False)
            st.download_button(
                "📥 Fields Template",
                csv_fields,
                "template_fields.csv",
                "text/csv",
                use_container_width=True
            )
        
        with col2:
            # Transactions template
            trans_template = pd.DataFrame({
                'date': ['2024-10-01', '2024-10-15'],
                'type': ['Income', 'Expense'],
                'amount': [50000, 15000],
                'category': ['Sale', 'Fertilizer'],
                'description': ['Rice harvest sale', 'NPK fertilizer purchase']
            })
            
            csv_trans = trans_template.to_csv(index=False)
            st.download_button(
                "📥 Transactions Template",
                csv_trans,
                "template_transactions.csv",
                "text/csv",
                use_container_width=True
            )
        
        with col3:
            # Products template
            products_template = pd.DataFrame({
                'name': ['Organic Rice', 'Wheat Flour'],
                'quantity': [100, 50],
                'price': [50, 40],
                'unit': ['kg', 'kg']
            })
            
            csv_products = products_template.to_csv(index=False)
            st.download_button(
                "📥 Products Template",
                csv_products,
                "template_products.csv",
                "text/csv",
                use_container_width=True
            )


def show_batch_import():
    """Batch import multiple files"""
    st.markdown("### 📦 Batch Import")
    
    uploaded_files = st.file_uploader(
        "Upload multiple files",
        type=['csv', 'xlsx', 'xls'],
        accept_multiple_files=True
    )
    
    if uploaded_files:
        st.info(f"📁 {len(uploaded_files)} files selected")
        
        importer = DataImporter()
        
        if st.button("📥 Import All Files", type="primary"):
            results = []
            
            progress_bar = st.progress(0)
            
            for idx, file in enumerate(uploaded_files):
                try:
                    data = importer.import_file(file)
                    results.append({
                        'file': file.name,
                        'status': 'Success',
                        'rows': len(data) if isinstance(data, pd.DataFrame) else 'N/A'
                    })
                except Exception as e:
                    results.append({
                        'file': file.name,
                        'status': 'Failed',
                        'error': str(e)
                    })
                
                progress_bar.progress((idx + 1) / len(uploaded_files))
            
            # Show results
            st.markdown("#### 📊 Import Results")
            results_df = pd.DataFrame(results)
            st.dataframe(results_df, use_container_width=True)
            
            success_count = sum(1 for r in results if r['status'] == 'Success')
            st.success(f"✅ {success_count}/{len(uploaded_files)} files imported successfully!")
