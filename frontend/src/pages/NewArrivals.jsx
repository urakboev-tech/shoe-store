import { useState, useEffect } from 'react';
import { useForm } from 'react-hook-form';
import { shoeAPI, brandAPI } from '../utils/api';
import { FaStar, FaClock, FaBox, FaCheckCircle, FaSpinner, FaPlus, FaTimes } from 'react-icons/fa';

const ArrivalFormModal = ({ isOpen, onClose, onSuccess, brands, types }) => {
  const { register, handleSubmit, reset, formState: { errors } } = useForm();
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    if (!isOpen) reset();
  }, [isOpen, reset]);

  const onSubmit = async (data) => {
    try {
      setIsSubmitting(true);
      const payload = {
        name: data.name,
        brandId: data.brandId,
        typeId: data.typeId,
        size: data.size,
        color: data.color,
        expectedQuantity: parseInt(data.expectedQuantity),
        sellingPrice: parseFloat(data.sellingPrice),
        expectedDate: new Date(data.expectedDate).toISOString()
      };
      await shoeAPI.createArrival(payload);
      onSuccess();
      onClose();
    } catch (error) {
      console.error('Error creating arrival:', error);
      alert('Failed to create new arrival');
    } finally {
      setIsSubmitting(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center p-4 z-50">
      <div className="bg-white rounded-2xl shadow-xl w-full max-w-2xl overflow-hidden flex flex-col max-h-[90vh]">
        <div className="flex items-center justify-between p-6 border-b border-gray-100">
          <h2 className="text-xl font-bold tracking-tight text-gray-900">Add New Arrival</h2>
          <button onClick={onClose} className="p-2 text-gray-400 hover:text-red-500 hover:bg-red-50 rounded-full transition-all">
            <FaTimes />
          </button>
        </div>

        <div className="p-6 overflow-y-auto">
          <form id="arrivalForm" onSubmit={handleSubmit(onSubmit)} className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="md:col-span-2">
              <label className="block text-sm font-medium text-gray-700 mb-1">Product Name</label>
              <input 
                {...register('name', { required: true })} 
                className="w-full px-4 py-2 border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none transition-all" 
                placeholder="e.g. Air Max 2024"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Brand</label>
              <select {...register('brandId', { required: true })} className="w-full px-4 py-2 border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none">
                <option value="">Select Brand</option>
                {brands.map(b => (
                  <option key={b.id || b._id} value={b.id || b._id}>{b.name}</option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Shoe Type</label>
              <select {...register('typeId', { required: true })} className="w-full px-4 py-2 border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none">
                <option value="">Select Type</option>
                {types.map(t => (
                  <option key={t.id || t._id} value={t.id || t._id}>{t.name}</option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Expected Size(s)</label>
              <input {...register('size', { required: true })} className="w-full px-4 py-2 border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none" placeholder="e.g. 40-44" />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Color</label>
              <input {...register('color', { required: true })} className="w-full px-4 py-2 border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none" placeholder="e.g. Black/White" />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Expected Qty</label>
              <input type="number" {...register('expectedQuantity', { required: true, min: 1 })} className="w-full px-4 py-2 border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none" placeholder="20" />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Expected Selling Price</label>
              <input type="number" {...register('sellingPrice', { required: true, min: 1 })} className="w-full px-4 py-2 border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none" placeholder="50.00" />
            </div>

            <div className="md:col-span-2">
              <label className="block text-sm font-medium text-gray-700 mb-1">Expected Arrival Date</label>
              <input type="date" {...register('expectedDate', { required: true })} className="w-full px-4 py-2 border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none bg-white" />
            </div>
          </form>
        </div>

        <div className="p-6 border-t border-gray-100 bg-gray-50 flex justify-end gap-3 mt-auto">
          <button type="button" onClick={onClose} className="px-5 py-2 text-gray-600 bg-white border border-gray-200 hover:bg-gray-100 rounded-lg font-medium transition-all">Cancel</button>
          <button 
            type="submit" 
            form="arrivalForm"
            disabled={isSubmitting}
            className="px-6 py-2 bg-blue-600 hover:bg-blue-700 text-white font-medium rounded-lg shadow-sm transition-all disabled:opacity-70 flex items-center gap-2"
          >
            {isSubmitting ? <FaSpinner className="animate-spin" /> : <FaCheckCircle />}
            Save Arrival
          </button>
        </div>
      </div>
    </div>
  );
};

const NewArrivals = () => {
  const [arrivals, setArrivals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isModalOpen, setIsModalOpen] = useState(false);
  
  // Data for modal dropdowns
  const [brands, setBrands] = useState([]);
  const [types, setTypes] = useState([]);

  useEffect(() => {
    fetchArrivals();
    fetchMetadata();
  }, []);

  const fetchMetadata = async () => {
    try {
      const [brandsRes, typesRes] = await Promise.all([
        brandAPI.getAll().catch(() => ({ data: [] })),
        shoeAPI.getTypes().catch(() => ({ data: [] }))
      ]);
      setBrands(Array.isArray(brandsRes.data) ? brandsRes.data : (brandsRes.data?.brands || []));
      setTypes(Array.isArray(typesRes.data) ? typesRes.data : (typesRes.data?.types || []));
    } catch (e) {
      console.error('Meta fetch error');
    }
  };

  const fetchArrivals = async () => {
    try {
      const { data } = await shoeAPI.getArrivals();
      setArrivals(data.arrivals || []);
    } catch (error) {
      console.error('Error:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleConvert = async (id) => {
    if (!window.confirm('Convert this arrival to active inventory?')) return;
    try {
      await shoeAPI.convertArrival(id);
      fetchArrivals();
    } catch (error) {
      console.error('Error converting arrival:', error);
      alert('Error converting arrival. Check console for details.');
    }
  };

  if (loading) return <div className="flex items-center justify-center h-96"><div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div></div>;

  return (
    <div className="space-y-6 fade-in pb-10">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold text-gray-800 tracking-tight">New Arrivals</h1>
        <button 
          onClick={() => setIsModalOpen(true)}
          className="bg-blue-600 hover:bg-blue-700 text-white px-5 py-2.5 rounded-xl text-sm font-semibold flex items-center gap-2 transition duration-200 shadow-sm"
        >
          <FaPlus /> Add Arrival
        </button>
      </div>

      <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
          {arrivals.map(arrival => (
            <div key={arrival._id} className="group bg-white border border-gray-100 rounded-2xl overflow-hidden hover:shadow-2xl transition-all duration-300 flex flex-col relative w-full">

              <div className="relative h-48 bg-gray-100 flex items-center justify-center overflow-hidden w-full">
                {arrival.images && arrival.images[0] ? (
                  <img src={arrival.images[0]} alt={arrival.name} className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" />
                ) : (
                  <div className="text-gray-400 text-5xl"><FaStar /></div>
                )}

                <div className="absolute top-3 left-3 bg-white/90 backdrop-blur-sm px-2 py-1 rounded-md shadow-sm flex items-center gap-1 text-xs font-bold text-gray-700">
                  <FaClock className="text-blue-500" />
                  {new Date(arrival.expectedDate).toLocaleDateString()}
                </div>

                <div className="absolute top-3 right-3">
                  {arrival.status === 'pending' ? (
                    <span className="px-3 py-1 bg-yellow-100 text-yellow-800 text-xs font-bold rounded-full shadow-sm flex items-center gap-1">
                      <FaSpinner className="animate-spin" /> Pending
                    </span>
                  ) : (
                    <span className="px-3 py-1 bg-green-100 text-green-800 text-xs font-bold rounded-full shadow-sm flex items-center gap-1">
                      <FaCheckCircle /> Arrived
                    </span>
                  )}
                </div>
              </div>

              <div className="p-5 flex-1 flex flex-col w-full">
                <div className="mb-3">
                  <h3 className="font-bold text-lg text-gray-900 leading-tight mb-1">{arrival.name}</h3>
                  <p className="text-gray-500 text-sm font-medium">{arrival.brand?.name} • {arrival.shoeType?.name}</p>
                </div>

                <div className="grid grid-cols-2 gap-y-2 gap-x-4 text-sm text-gray-600 mb-5 bg-gray-50 p-3 rounded-xl border border-gray-100 w-full">
                  <div>
                    <span className="text-xs text-gray-500 block mb-0.5">Size</span>
                    <span className="font-medium text-gray-900">{arrival.size}</span>
                  </div>
                  <div>
                    <span className="text-xs text-gray-500 block mb-0.5">Color</span>
                    <span className="font-medium text-gray-900">{arrival.color}</span>
                  </div>
                  <div>
                    <span className="text-xs text-gray-500 block mb-0.5">Expected Qty</span>
                    <span className="font-bold text-blue-600">{arrival.expectedQuantity}</span>
                  </div>
                  <div>
                    <span className="text-xs text-gray-500 block mb-0.5">Selling Price</span>
                    <span className="font-bold text-green-600">${arrival.sellingPrice}</span>
                  </div>
                </div>

                <div className="mt-auto pt-2 w-full">
                  {arrival.status === 'pending' && !arrival.convertedToShoe ? (
                    <button
                      onClick={() => handleConvert(arrival._id)}
                      className="w-full flex items-center justify-center gap-2 py-2.5 bg-blue-600 text-white text-sm font-medium rounded-lg hover:bg-blue-700 transition-colors shadow-sm hover:shadow-md"
                    >
                      <FaBox /> Convert to Inventory
                    </button>
                  ) : arrival.convertedToShoe ? (
                    <div className="w-full flex items-center justify-center gap-2 py-2.5 bg-green-50 text-green-700 text-sm font-bold rounded-lg border border-green-100">
                      <FaCheckCircle /> Added to Inventory
                    </div>
                  ) : null}
                </div>
              </div>
            </div>
          ))}
        </div>

        {arrivals.length === 0 && (
          <div className="text-center py-16 bg-gray-50 rounded-xl border border-dashed border-gray-200">
            <div className="text-gray-300 text-6xl flex justify-center mb-4"><FaStar /></div>
            <h3 className="text-xl font-medium text-gray-900 mb-1">No new arrivals</h3>
            <p className="text-gray-500">Check back later for upcoming inventory.</p>
          </div>
        )}
      </div>

      <ArrivalFormModal 
        isOpen={isModalOpen} 
        onClose={() => setIsModalOpen(false)} 
        onSuccess={fetchArrivals}
        brands={brands}
        types={types}
      />
    </div>
  );
};

export default NewArrivals;
