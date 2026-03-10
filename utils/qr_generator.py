"""
QR Code Generator for Smart Agriculture Assistant
Generate QR codes for fields, products, transactions, and more
"""

import streamlit as st
import qrcode
from PIL import Image
import io
import base64
from datetime import datetime
import json

class QRCodeGenerator:
    """Generate and manage QR codes"""
    
    def __init__(self):
        self.default_config = {
            'version': 1,
            'error_correction': qrcode.constants.ERROR_CORRECT_H,
            'box_size': 10,
            'border': 4,
        }
    
    def generate_qr(self, data, config=None):
        """
        Generate QR code from data
        
        Args:
            data: String data to encode
            config: Optional configuration dict
            
        Returns:
            PIL Image object
        """
        if config is None:
            config = self.default_config
        
        qr = qrcode.QRCode(
            version=config.get('version', 1),
            error_correction=config.get('error_correction', qrcode.constants.ERROR_CORRECT_H),
            box_size=config.get('box_size', 10),
            border=config.get('border', 4),
        )
        
        qr.add_data(data)
        qr.make(fit=True)
        
        img = qr.make_image(
            fill_color=config.get('fill_color', 'black'),
            back_color=config.get('back_color', 'white')
        )
        
        return img
    
    def generate_field_qr(self, field_id, field_name, crop, area):
        """Generate QR code for farm field"""
        data = {
            'type': 'field',
            'id': field_id,
            'name': field_name,
            'crop': crop,
            'area': area,
            'generated': datetime.now().isoformat()
        }
        return self.generate_qr(json.dumps(data))
    
    def generate_product_qr(self, product_id, product_name, quantity, price):
        """Generate QR code for product"""
        data = {
            'type': 'product',
            'id': product_id,
            'name': product_name,
            'quantity': quantity,
            'price': price,
            'generated': datetime.now().isoformat()
        }
        return self.generate_qr(json.dumps(data))
    
    def generate_transaction_qr(self, transaction_id, amount, date, type):
        """Generate QR code for transaction"""
        data = {
            'type': 'transaction',
            'id': transaction_id,
            'amount': amount,
            'date': date,
            'trans_type': type,
            'generated': datetime.now().isoformat()
        }
        return self.generate_qr(json.dumps(data))
    
    def generate_contact_qr(self, name, phone, email, address):
        """Generate QR code for contact (vCard format)"""
        vcard = f"""BEGIN:VCARD
VERSION:3.0
FN:{name}
TEL:{phone}
EMAIL:{email}
ADR:{address}
END:VCARD"""
        return self.generate_qr(vcard)
    
    def generate_url_qr(self, url):
        """Generate QR code for URL"""
        return self.generate_qr(url)
    
    def add_logo(self, qr_image, logo_path, logo_size_ratio=0.3):
        """
        Add logo to center of QR code
        
        Args:
            qr_image: PIL Image of QR code
            logo_path: Path to logo image
            logo_size_ratio: Size of logo relative to QR code
        """
        try:
            logo = Image.open(logo_path)
            
            # Calculate logo size
            qr_width, qr_height = qr_image.size
            logo_size = int(qr_width * logo_size_ratio)
            
            # Resize logo
            logo = logo.resize((logo_size, logo_size), Image.Resampling.LANCZOS)
            
            # Create circular mask for logo
            mask = Image.new('L', (logo_size, logo_size), 0)
            from PIL import ImageDraw
            draw = ImageDraw.Draw(mask)
            draw.ellipse((0, 0, logo_size, logo_size), fill=255)
            
            # Calculate position
            logo_pos = ((qr_width - logo_size) // 2, (qr_height - logo_size) // 2)
            
            # Paste logo
            qr_image.paste(logo, logo_pos, mask)
            
            return qr_image
        except Exception as e:
            print(f"Error adding logo: {e}")
            return qr_image
    
    def image_to_bytes(self, image):
        """Convert PIL Image to bytes"""
        buf = io.BytesIO()
        image.save(buf, format='PNG')
        return buf.getvalue()
    
    def image_to_base64(self, image):
        """Convert PIL Image to base64 string"""
        img_bytes = self.image_to_bytes(image)
        return base64.b64encode(img_bytes).decode()


# Streamlit UI Components
def show_qr_generator():
    """Display QR code generator interface"""
    st.markdown("### 📱 QR Code Generator")
    
    qr_gen = QRCodeGenerator()
    
    # QR Type Selection
    qr_type = st.selectbox(
        "QR Code Type",
        ["Field/Plot", "Product", "Transaction", "Contact", "URL", "Custom"]
    )
    
    qr_image = None
    qr_data = None
    
    if qr_type == "Field/Plot":
        col1, col2 = st.columns(2)
        with col1:
            field_id = st.text_input("Field ID", value="F001")
            field_name = st.text_input("Field Name", value="North Field")
        with col2:
            crop = st.text_input("Crop", value="Rice")
            area = st.number_input("Area (hectares)", value=5.0, step=0.1)
        
        if st.button("Generate Field QR", use_container_width=True, type="primary"):
            qr_image = qr_gen.generate_field_qr(field_id, field_name, crop, area)
            qr_data = f"Field: {field_name} ({field_id})"
    
    elif qr_type == "Product":
        col1, col2 = st.columns(2)
        with col1:
            product_id = st.text_input("Product ID", value="P001")
            product_name = st.text_input("Product Name", value="Organic Rice")
        with col2:
            quantity = st.number_input("Quantity (kg)", value=100.0, step=1.0)
            price = st.number_input("Price per kg (₹)", value=50.0, step=1.0)
        
        if st.button("Generate Product QR", use_container_width=True, type="primary"):
            qr_image = qr_gen.generate_product_qr(product_id, product_name, quantity, price)
            qr_data = f"Product: {product_name}"
    
    elif qr_type == "Transaction":
        col1, col2 = st.columns(2)
        with col1:
            trans_id = st.text_input("Transaction ID", value="T001")
            amount = st.number_input("Amount (₹)", value=5000.0, step=100.0)
        with col2:
            trans_date = st.date_input("Date")
            trans_type = st.selectbox("Type", ["Sale", "Purchase", "Payment"])
        
        if st.button("Generate Transaction QR", use_container_width=True, type="primary"):
            qr_image = qr_gen.generate_transaction_qr(trans_id, amount, str(trans_date), trans_type)
            qr_data = f"Transaction: {trans_id}"
    
    elif qr_type == "Contact":
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Name", value="John Farmer")
            phone = st.text_input("Phone", value="+91 9876543210")
        with col2:
            email = st.text_input("Email", value="john@farm.com")
            address = st.text_input("Address", value="Village, District, State")
        
        if st.button("Generate Contact QR", use_container_width=True, type="primary"):
            qr_image = qr_gen.generate_contact_qr(name, phone, email, address)
            qr_data = f"Contact: {name}"
    
    elif qr_type == "URL":
        url = st.text_input("URL", value="https://example.com", placeholder="https://...")
        
        if st.button("Generate URL QR", use_container_width=True, type="primary"):
            qr_image = qr_gen.generate_url_qr(url)
            qr_data = f"URL: {url}"
    
    elif qr_type == "Custom":
        custom_data = st.text_area(
            "Custom Data",
            placeholder="Enter any text, JSON, or data...",
            height=150
        )
        
        if st.button("Generate Custom QR", use_container_width=True, type="primary"):
            if custom_data:
                qr_image = qr_gen.generate_qr(custom_data)
                qr_data = "Custom Data"
    
    # Display QR Code
    if qr_image:
        st.markdown("---")
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown(f"#### 📱 Generated QR Code - {qr_data}")
            st.image(qr_image, caption=qr_data, width=300)
        
        with col2:
            st.markdown("#### 💾 Download Options")
            
            # Download as PNG
            img_bytes = qr_gen.image_to_bytes(qr_image)
            st.download_button(
                label="📥 Download PNG",
                data=img_bytes,
                file_name=f"qr_code_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png",
                mime="image/png",
                use_container_width=True
            )
            
            # Add logo option
            if st.checkbox("Add Logo to QR"):
                logo_file = st.file_uploader("Upload Logo", type=['png', 'jpg', 'jpeg'])
                if logo_file:
                    logo = Image.open(logo_file)
                    qr_with_logo = qr_gen.add_logo(qr_image.copy(), logo_file)
                    st.image(qr_with_logo, caption="QR with Logo", width=300)
                    
                    logo_img_bytes = qr_gen.image_to_bytes(qr_with_logo)
                    st.download_button(
                        label="📥 Download with Logo",
                        data=logo_img_bytes,
                        file_name=f"qr_logo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png",
                        mime="image/png",
                        use_container_width=True
                    )
        
        # Print option
        st.markdown("---")
        if st.button("🖨️ Print QR Code", use_container_width=True):
            st.info("Opening print dialog... Use browser's print function (Ctrl+P)")
            st.markdown(f"""
            <script>
                window.print();
            </script>
            """, unsafe_allow_html=True)


def show_qr_scanner():
    """Display QR code scanner interface (placeholder for camera integration)"""
    st.markdown("### 📷 QR Code Scanner")
    st.info("📱 QR Code scanning requires camera access. Use your mobile device camera app to scan QR codes.")
    
    # Manual input option
    st.markdown("#### Or Enter QR Data Manually")
    qr_data = st.text_area("Scanned QR Data", placeholder="Paste QR code data here...")
    
    if qr_data:
        st.success("✅ QR Data Received")
        
        try:
            # Try to parse as JSON
            data = json.loads(qr_data)
            st.json(data)
            
            # Display based on type
            if data.get('type') == 'field':
                st.info(f"🌾 Field: {data.get('name')} | Crop: {data.get('crop')} | Area: {data.get('area')} ha")
            elif data.get('type') == 'product':
                st.info(f"📦 Product: {data.get('name')} | Qty: {data.get('quantity')} | Price: ₹{data.get('price')}")
            elif data.get('type') == 'transaction':
                st.info(f"💰 Transaction: {data.get('id')} | Amount: ₹{data.get('amount')} | Type: {data.get('trans_type')}")
        except:
            # Plain text
            st.write(f"**Data:** {qr_data}")


def show_qr_batch_generator():
    """Generate multiple QR codes at once"""
    st.markdown("### 📦 Batch QR Code Generator")
    
    batch_type = st.selectbox("Batch Type", ["Fields", "Products", "Transactions"])
    
    if batch_type == "Fields":
        st.markdown("#### Generate QR Codes for Multiple Fields")
        
        # CSV upload
        csv_file = st.file_uploader("Upload Field Data (CSV)", type=['csv'])
        
        if csv_file:
            import pandas as pd
            df = pd.read_csv(csv_file)
            st.dataframe(df)
            
            if st.button("Generate All QR Codes", type="primary"):
                qr_gen = QRCodeGenerator()
                
                with st.spinner(f"Generating {len(df)} QR codes..."):
                    for idx, row in df.iterrows():
                        qr_image = qr_gen.generate_field_qr(
                            row.get('id', f'F{idx+1}'),
                            row.get('name', 'Field'),
                            row.get('crop', 'N/A'),
                            row.get('area', 0)
                        )
                        
                        col1, col2, col3 = st.columns([1, 2, 1])
                        with col2:
                            st.image(qr_image, caption=f"{row.get('name')}", width=200)
                
                st.success(f"✅ Generated {len(df)} QR codes!")
        else:
            st.info("📄 Upload a CSV file with columns: id, name, crop, area")
            
            # Sample data
            st.markdown("**Sample CSV Format:**")
            sample_data = """id,name,crop,area
F001,North Field,Rice,5.5
F002,South Field,Wheat,8.2
F003,East Field,Cotton,6.8"""
            st.code(sample_data, language='csv')
