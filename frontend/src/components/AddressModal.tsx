import { MapPin, Edit, Trash2, Plus } from 'lucide-react';
import { useState, useEffect } from 'react';

interface Address {
  id: number;
  type: string;
  street: string;
  city: string;
  state: string;
  zipCode: string;
  isDefault: boolean;
}

interface AddressModalProps {
  isOpen: boolean;
  onClose: () => void;
  userData: any;
  onUpdateUser: (userData: any) => void;
}

export function AddressModal({ isOpen, onClose, userData, onUpdateUser }: AddressModalProps) {
  const [addresses, setAddresses] = useState<Address[]>([]);
  const [showAddressForm, setShowAddressForm] = useState(false);
  const [editingAddress, setEditingAddress] = useState<Address | null>(null);
  const [formData, setFormData] = useState({
    type: 'Home',
    street: '',
    city: '',
    state: '',
    zipCode: '',
    isDefault: false
  });

  // Load user addresses on component mount
  useEffect(() => {
    if (isOpen && userData) {
      const loadAddresses = () => {
        const userAddresses = [];
        
        // Add shipping address from user data if exists
        if (userData.addresses && userData.addresses.length > 0) {
          userData.addresses.forEach((addr: string, index: number) => {
            if (addr && addr.trim()) {
              userAddresses.push({
                id: index + 1,
                type: 'Saved Address',
                street: addr,
                city: '',
                state: '',
                zipCode: '',
                isDefault: true
              });
            }
          });
        }
        
        setAddresses(userAddresses);
      };
      
      loadAddresses();
    }
  }, [isOpen, userData]);

  const handleAddressSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    const newAddress: Address = {
      id: editingAddress ? editingAddress.id : Date.now(),
      ...formData
    };

    let updatedAddresses;
    if (editingAddress) {
      updatedAddresses = addresses.map(addr => 
        addr.id === editingAddress.id ? newAddress : addr
      );
    } else {
      updatedAddresses = [...addresses, newAddress];
    }

    // If this is set as default, remove default from others
    if (newAddress.isDefault) {
      updatedAddresses = updatedAddresses.map(addr => 
        addr.id === newAddress.id ? addr : { ...addr, isDefault: false }
      );
    }

    try {
      // Format addresses as complete address strings for database storage
      const formattedAddresses = updatedAddresses.map(addr => 
        `${addr.street}, ${addr.city}, ${addr.state} ${addr.zipCode}`
      );

      const response = await fetch(`http://127.0.0.1:8000/auth/user/${userData.id}/profile`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ 
          addresses: formattedAddresses
        })
      });

      if (response.ok) {
        setAddresses(updatedAddresses);
        onUpdateUser({ ...userData, addresses: formattedAddresses });
        setShowAddressForm(false);
        setEditingAddress(null);
        setFormData({
          type: 'Home',
          street: '',
          city: '',
          state: '',
          zipCode: '',
          isDefault: false
        });
      }
    } catch (error) {
      console.error('Failed to update addresses:', error);
    }
  };

  const handleEditAddress = (address: Address) => {
    setEditingAddress(address);
    setFormData({
      type: address.type,
      street: address.street,
      city: address.city,
      state: address.state,
      zipCode: address.zipCode,
      isDefault: address.isDefault
    });
    setShowAddressForm(true);
  };

  const handleDeleteAddress = async (addressId: number) => {
    const updatedAddresses = addresses.filter(addr => addr.id !== addressId);
    
    try {
      // Format addresses as complete address strings for database storage
      const formattedAddresses = updatedAddresses.map(addr => 
        `${addr.street}, ${addr.city}, ${addr.state} ${addr.zipCode}`
      );

      const response = await fetch(`http://127.0.0.1:8000/auth/user/${userData.id}/profile`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ 
          addresses: formattedAddresses
        })
      });

      if (response.ok) {
        setAddresses(updatedAddresses);
        onUpdateUser({ ...userData, addresses: formattedAddresses });
      }
    } catch (error) {
      console.error('Failed to delete address:', error);
    }
  };

  if (!isOpen) return null;

  return (
    <div 
      className="fixed top-0 left-0 w-full h-full bg-black bg-opacity-50 flex items-center justify-center" 
      style={{ zIndex: 9999, position: 'fixed' }}
      onClick={(e) => {
        if (e.target === e.currentTarget) {
          onClose();
        }
      }}
    >
      <div className="bg-white rounded-lg p-6 w-full max-w-4xl mx-4 max-h-[80vh] overflow-y-auto">
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-xl font-bold text-gray-800">My Addresses</h2>
          <button
            onClick={onClose}
            className="text-gray-500 hover:text-gray-700 text-2xl"
          >
            ×
          </button>
        </div>

        <div className="mb-6">
          <button
            onClick={() => setShowAddressForm(true)}
            className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
          >
            <Plus className="w-4 h-4" />
            Add Address
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {addresses.map((address) => (
            <div key={address.id} className="border border-gray-200 rounded-lg p-4 relative">
              {address.isDefault && (
                <span className="absolute top-2 right-2 bg-green-100 text-green-800 text-xs px-2 py-1 rounded-full">
                  Default
                </span>
              )}
              
              <div className="flex items-start gap-3 mb-3">
                <MapPin className="w-5 h-5 text-gray-600 mt-1" />
                <div className="flex-1">
                  <p className="font-medium text-gray-800">{address.type}</p>
                  <p className="text-sm text-gray-600 mt-1">
                    {address.street}<br />
                    {address.city}, {address.state} {address.zipCode}
                  </p>
                </div>
              </div>
              
              <div className="flex gap-2">
                <button
                  onClick={() => handleEditAddress(address)}
                  className="flex items-center gap-1 px-3 py-1 text-sm text-blue-600 hover:bg-blue-50 rounded"
                >
                  <Edit className="w-3 h-3" />
                  Edit
                </button>
                <button
                  onClick={() => handleDeleteAddress(address.id)}
                  className="flex items-center gap-1 px-3 py-1 text-sm text-red-600 hover:bg-red-50 rounded"
                >
                  <Trash2 className="w-3 h-3" />
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>

        {addresses.length === 0 && (
          <div className="text-center py-8 text-gray-500">
            <MapPin className="w-12 h-12 mx-auto mb-4 text-gray-300" />
            <p>No addresses added yet</p>
            <p className="text-sm">Add an address to get started</p>
          </div>
        )}

        {showAddressForm && (
          <div className="fixed top-0 left-0 w-full h-full bg-black bg-opacity-50 flex items-center justify-center" style={{ zIndex: 10000 }}>
            <div className="bg-white rounded-lg p-6 w-full max-w-md mx-4">
              <h3 className="text-lg font-semibold mb-4">
                {editingAddress ? 'Edit Address' : 'Add New Address'}
              </h3>
              
              <form onSubmit={handleAddressSubmit} className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Address Type
                  </label>
                  <select
                    value={formData.type}
                    onChange={(e) => setFormData({ ...formData, type: e.target.value })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  >
                    <option value="Home">Home</option>
                    <option value="Work">Work</option>
                    <option value="Other">Other</option>
                  </select>
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Street Address
                  </label>
                  <input
                    type="text"
                    value={formData.street}
                    onChange={(e) => setFormData({ ...formData, street: e.target.value })}
                    required
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
                
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      City
                    </label>
                    <input
                      type="text"
                      value={formData.city}
                      onChange={(e) => setFormData({ ...formData, city: e.target.value })}
                      required
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      State
                    </label>
                    <input
                      type="text"
                      value={formData.state}
                      onChange={(e) => setFormData({ ...formData, state: e.target.value })}
                      required
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  </div>
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    ZIP Code
                  </label>
                  <input
                    type="text"
                    value={formData.zipCode}
                    onChange={(e) => setFormData({ ...formData, zipCode: e.target.value })}
                    required
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
                
                <div className="flex items-center gap-2">
                  <input
                    type="checkbox"
                    id="isDefault"
                    checked={formData.isDefault}
                    onChange={(e) => setFormData({ ...formData, isDefault: e.target.checked })}
                    className="rounded"
                  />
                  <label htmlFor="isDefault" className="text-sm text-gray-700">
                    Set as default address
                  </label>
                </div>
                
                <div className="flex gap-3 pt-4">
                  <button
                    type="button"
                    onClick={() => {
                      setShowAddressForm(false);
                      setEditingAddress(null);
                      setFormData({
                        type: 'Home',
                        street: '',
                        city: '',
                        state: '',
                        zipCode: '',
                        isDefault: false
                      });
                    }}
                    className="flex-1 px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    className="flex-1 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
                  >
                    {editingAddress ? 'Update' : 'Add'} Address
                  </button>
                </div>
              </form>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
