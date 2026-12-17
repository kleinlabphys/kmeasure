from qcodes.parameters import MultiParameter
import numpy as np

class MFLIDemodPoller(MultiParameter):
    def __init__(self, name, zi_session, device, poll_time, timeout=10, demod_channel=0):
        super().__init__(
            name,
            names = (f'demod{demod_channel+1}_poll_timestamp',
                     f'demod{demod_channel+1}_x',
                     f'demod{demod_channel+1}_y',
                     f'demod{demod_channel+1}_frequency',
                     f'demod{demod_channel+1}_phase',
                     f'demod{demod_channel+1}_dio',
                     f'demod{demod_channel+1}_auxin0',
                     f'demod{demod_channel+1}_auxin1'),
            shapes = ((),(),(),(),(),(),(),()),
            labels = (f'demod{demod_channel+1}_poll_timestamp',
                     f'demod{demod_channel+1}_x',
                     f'demod{demod_channel+1}_y',
                     f'demod{demod_channel+1}_frequency',
                     f'demod{demod_channel+1}_phase',
                     f'demod{demod_channel+1}_dio',
                     f'demod{demod_channel+1}_auxin0',
                     f'demod{demod_channel+1}_auxin1'),
            setpoints = ((),(),(),(),(),(),(),()),
            docstring = "QCoDeS friendly wrapper for zhinst poll method. Polls demod 'device' and for poll_param. "
        )
        self.zi_session = zi_session
        self.device = device
        self.demod_channel = demod_channel
        self.timeout = timeout
        self.poll_time = poll_time
        
    def get_raw(self):
        zi_session = self.zi_session
        device = self.device
        demod_channel = self.demod_channel
        poll_time = self.poll_time
        timeout = self.timeout
        device.demods[demod_channel].sample.subscribe() # can I move this out of the get_raw method? 

        # attempt multiple polls in case of connectivity issues
        NUM_ATTEMPTS = 5
        data = {}
        for attempt in range(NUM_ATTEMPTS):
            data = zi_session.poll(poll_time, timeout)
            if data:
                break
            else: 
                raise RuntimeError(f"Failed to poll {self.device} on channel {self.demod_channel} after {NUM_ATTEMPTS} tries.")
                
        device.demods[demod_channel].sample.unsubscribe() # ^^^ 
        sample_key = list(data.keys())[demod_channel] # changed this    
        sample = data[sample_key]

        timestamp = np.mean(sample['timestamp'])
        x = np.mean(sample['x'])
        y = np.mean(sample['y'])
        frequency = np.mean(sample['frequency'])
        phase = np.mean(sample['phase'])
        dio = np.mean(sample['dio'])
        auxin0 = np.mean(sample['auxin0'])
        auxin1 = np.mean(sample['auxin1'])

        return (
            timestamp,
            x,
            y,
            frequency,
            phase,
            dio,
            auxin0,
            auxin1
        )